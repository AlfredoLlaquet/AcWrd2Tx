"""Compare the released baseline, first evaluation and final reader on every input.

Run this script under unshare -rn on Linux, outside the acquisition process.
No document text or document output goes into the reports. See docs/comparison.md.
"""
import argparse
from collections import Counter
import csv
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from hashlib import sha256
from pathlib import Path
import subprocess

from review import CORPUS, rows


def inventory(root):
    for row in rows(CORPUS / "results.tsv"):
        yield row, "Original", root / "samples" / row["set"] / row["name"]
    for row in rows(CORPUS / "binhex.tsv"):
        yield row, "Macintosh forks", root / "mac-data" / "forks" / f"{int(row['index']):03d}.doc"
    for table in [CORPUS / "expanded.tsv", *sorted(CORPUS.glob("expanded-govdocs-*.tsv"))]:
        for row in rows(table):
            yield row, row["source"], root / "expanded" / "files" / (row["sha256"] + ".doc")
    for row in rows(CORPUS / "laboratory.tsv"):
        os2 = "OS2" in row["disk"]
        yield (row, "OS/2" if os2 else "Windows 1.x",
               root / "lab" / ("os2" if os2 else "demo") / (row["sha256"] + ".doc"))
    for name in ("lesson", "tutorial"):
        for row in rows(CORPUS / f"laboratory-{name}s.tsv"):
            yield row, "Windows 2.x", root / "lab" / name / (row["sha256"] + ".doc")
    for row in rows(CORPUS / "division-dos.tsv"):
        yield row, "DOS and Xenix", root / "dos-files" / (row["sha256"] + ".doc")


def run(program, data):
    result = subprocess.run([program, "-"], input=data, capture_output=True, timeout=15)
    code = result.returncode
    if code not in (0, 1, 3, 4, 5, 6) or (code > 1 and result.stdout):
        raise ValueError(f"{program} returned an unexpected result, status {code}.")
    text = result.stdout.decode("utf-8")
    return code, len(text), not text.strip(), sha256(result.stdout).hexdigest(), result.stderr


def compare(item, programs):
    digest, (group, path) = item
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {path}.")
    outcomes = [run(program, data) for program in programs]
    return digest, group, outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of the five private sample directories")
    parser.add_argument("baseline", type=Path)
    parser.add_argument("first", type=Path)
    parser.add_argument("final", type=Path)
    parser.add_argument("out", type=Path, help="New folder for the two tables")
    args = parser.parse_args()
    args.out.mkdir(mode=0o700)
    inputs = {}
    for row, group, path in inventory(args.root):
        inputs.setdefault(row["sha256"], (group, path))
    if len(inputs) != 11619:
        raise ValueError("Check the inventories and the rules for counting duplicates.")
    earlier = {}
    for name in ("review-original.tsv", "review-development-*.tsv", "review-evaluation-*.tsv"):
        for table in CORPUS.glob(name):
            for row in rows(table):
                if row["input"] in earlier:
                    raise ValueError("A document appears twice in the first results.")
                earlier[row["input"]] = row
    if set(earlier) != {key[:20] for key in inputs} or len(earlier) != len(inputs):
        raise ValueError("The published results and the inventory differ.")
    programs = [p.resolve(strict=True) for p in (args.baseline, args.first, args.final)]
    totals = {}
    changes = []
    with ThreadPoolExecutor(max_workers=4) as readers:
        for digest, group, results in readers.map(partial(compare, programs=programs), inputs.items()):
            old, first, final = results
            published = earlier[digest[:20]]
            if [str(old[0]), str(first[0])] != [published["old_exit"], published["new_exit"]]:
                raise ValueError(f"Different first results for {digest}.")
            if first != final:
                changes.append([digest, group, first[0], final[0], final[1], final[3]])
            for key in (group, "All"):
                counts = totals.setdefault(key, Counter())
                for label, result in zip(("old", "first", "final"), results):
                    status = ("clean", "warning")[result[0]] if result[0] <= 1 else "no_text"
                    counts[label + "_" + status] += 1
                    counts[label + "_blank"] += int(result[0] <= 1 and result[2])
                counts["newly_read"] += int(old[0] > 1 and final[0] <= 1)
                counts["no_longer_read"] += int(old[0] <= 1 and final[0] > 1)
                counts["same_bytes"] += int(old[0] <= 1 and old[3] == final[3])
    with (args.out / "recovery.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["sha256", "group", "first_exit", "final_exit", "characters", "output_sha256"])
        writer.writerows(sorted(changes))
    with (args.out / "comparison.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        labels = [stage + "_" + outcome for stage in ("old", "first", "final")
                  for outcome in ("clean", "warning", "no_text", "blank")]
        labels += ["newly_read", "no_longer_read", "same_bytes"]
        writer.writerow(["group", *labels])
        for group, counter in sorted(totals.items()):
            writer.writerow([group, *(counter[k] for k in labels)])
    print("Distinct inputs", len(inputs), "Changes after the first evaluation", len(changes))
    print(dict(totals["All"]))


if __name__ == "__main__":
    main()
