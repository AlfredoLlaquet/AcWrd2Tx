"""Assemble the five tested packages and verify GitHub's immutable publication."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

REPOSITORY = "AlfredoLlaquet/AcWrd2Tx"
BASE = "https://github.com/" + REPOSITORY
TAG = "v0.0.2"
DOWNLOAD = BASE + "/releases/download/" + TAG + "/"
PACKAGES = sorted("acwrd2tx-0.0.2-" + platform for platform in (
    "FreeBSD-15.1-amd64.pkg",
    "OpenBSD-8.0-amd64.tgz",
    "Ubuntu-24.04-x86_64.tar.gz",
    "macOS-15-arm64.dmg",
    "Windows-10-11-x64.exe",
))
CHECKSUMS = "SHA256SUMS"
FILES = PACKAGES + [CHECKSUMS]


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def api(path, *args):
    data = subprocess.check_output(["gh", "api", "repos/" + REPOSITORY + "/" + path, *args],
                                   timeout=60)
    return json.loads(data)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checksum_list(hashes):
    return "".join(f"{hashes[name]}  {name}\n" for name in PACKAGES).encode("ascii")


def check_readme():
    readme = Path("README.md").read_text(encoding="utf-8")
    require("(" + BASE + "/releases/tag/" + TAG + ")" in readme, "Missing release link.")
    links = set(re.findall(r"\((" + re.escape(BASE + "/releases/download/") + r"[^)]+)\)", readme))
    require(links == {DOWNLOAD + name for name in FILES},
            "The download links must point to exactly the six files in this release.")
    require("(" + BASE + "/archive/refs/tags/" + TAG + ".zip)" in readme,
            "The source archive must match the release tag.")


def assemble(folder):
    require(sorted(p.name for p in folder.iterdir()) == PACKAGES,
            "The build must supply exactly the five expected packages.")
    hashes = {}
    for name in PACKAGES:
        file = folder / name
        require(file.is_file() and not file.is_symlink() and file.stat().st_size > 0,
                "Invalid package " + name)
        hashes[name] = digest(file.read_bytes())
    (folder / CHECKSUMS).write_bytes(checksum_list(hashes))
    print(checksum_list(hashes).decode("ascii"), flush=True)


def check_assets(release, folder=None):
    assets = release["assets"]
    require(sorted(a["name"] for a in assets) == sorted(FILES), "The asset list is incomplete.")
    for asset in assets:
        name = asset["name"]
        require(asset["state"] == "uploaded" and asset["size"] > 0, "Incomplete upload " + name)
        if folder is not None:
            data = (folder / name).read_bytes()
            require(asset["size"] == len(data) and asset["digest"] == "sha256:" + digest(data),
                    "The uploaded asset differs from the tested file " + name)


def verify(commit):
    check_readme()
    release = api("releases/tags/" + TAG)
    require(not release["draft"] and release.get("immutable") is True,
            "GitHub has not confirmed immutable publication. Leave the branches alone.")
    require(release["tag_name"] == TAG and api("commits/" + TAG)["sha"] == commit,
            "The tag does not resolve to the tested commit.")
    check_assets(release)
    hashes = {}
    for asset in release["assets"]:
        name = asset["name"]
        url = DOWNLOAD + name
        require(asset["browser_download_url"] == url, "Unexpected download address for " + name)
        data = subprocess.check_output(["curl", "--fail", "--silent", "--show-error",
                                        "--location", "--proto", "=https", "--max-time", "75",
                                        "--retry", "2", url], timeout=240)
        hashes[name] = digest(data)
        require(len(data) == asset["size"] and asset["digest"] == "sha256:" + hashes[name],
                "The downloaded asset differs from GitHub's digest for " + name)
        if name == CHECKSUMS:
            checksums = data
    require(checksums == checksum_list(hashes), "The downloaded checksums disagree.")
    print("Verified immutable release", release["html_url"], commit)
    print(checksums.decode("ascii"))
    print(hashes[CHECKSUMS], CHECKSUMS)


def publish():
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY and
            os.environ.get("GITHUB_EVENT_NAME") == "push" and
            os.environ.get("GITHUB_REF", "").startswith("refs/heads/"),
            "Only the designated repository workflow can publish.")
    commit = os.environ["GITHUB_SHA"]
    require(subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == commit,
            "The checked out revision differs from the build.")
    ref = "git/ref/heads/" + os.environ["GITHUB_REF_NAME"]
    require(api(ref)["object"]["sha"] == commit, "The working branch has moved.")
    require(all(r["tag_name"] != TAG for r in api("releases")),
            "An existing draft or release needs review. No files have been replaced.")
    require(all(t["name"] != TAG for t in api("tags")), "The tag already exists.")
    folder = Path("dist")
    check_readme()
    assemble(folder)
    run = BASE + "/actions/runs/" + os.environ["GITHUB_RUN_ID"]
    notes = f"""AcWrd2Tx recovers plain UTF-8 text from legacy Microsoft Word files. It includes a command-line reader, a C header and static and shared libraries. It needs no office suite.

This version reads additional fast saves, recovers more historical character sets and keeps many table rows on separate lines. The [comparison report]({BASE}/blob/{TAG}/docs/comparison.md) explains what we recovered, what we could verify independently and where the evidence runs out.

Start with the [installation instructions and test results]({BASE}/blob/{TAG}/README.md). Check the package against SHA256SUMS before installing. The local OpenBSD package and desktop installers have no publisher signature. The macOS installer is not notarized.

We designed the portable reader for BSD first. This [build and installation run]({run}) tested native FreeBSD and OpenBSD packages, the Ubuntu archive, the Apple silicon disk image and the Windows x64 installer. We tested Windows Server 2025 x64 and Windows 11 through x64 emulation. Windows 10 remains untested.

See the [compatibility table]({BASE}/blob/{TAG}/docs/compatibility.md) before relying on an early file. The DOS, SCO Xenix, classic Macintosh, early Windows, OS/2 and Word 6/95 readers are experimental. Review recovered text for hidden passages and tracked deletions before sharing it.

Source commit {commit}. Licensed under BSD 2-Clause."""
    draft = api("releases", "--method", "POST", "-f", "tag_name=" + TAG,
                "-f", "target_commitish=" + commit, "-F", "draft=true",
                "-f", "name=AcWrd2Tx 0.0.2", "-f", "body=" + notes)
    path = "releases/" + str(draft["id"])
    require(draft["draft"] and draft["target_commitish"] == commit, "Unexpected draft target.")
    subprocess.run(["gh", "release", "upload", TAG, "--repo", REPOSITORY,
                    *[str(folder / name) for name in FILES]], check=True, timeout=180)
    draft = api(path)
    require(draft["draft"] and draft["target_commitish"] == commit and draft["tag_name"] == TAG,
            "The draft target changed.")
    check_assets(draft, folder)
    require(api(ref)["object"]["sha"] == commit, "The branch changed during verification.")
    print("All six uploaded files match the tested build. Publishing the draft.", flush=True)
    api(path, "--method", "PATCH", "-F", "draft=false")
    time.sleep(8)
    verify(commit)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--verify" and re.fullmatch("[0-9a-f]{40}", sys.argv[2]):
        verify(sys.argv[2])
    elif sys.argv[1:] == ["--publish"]:
        publish()
    else:
        raise SystemExit("Supply --verify followed by the full tested Git commit identifier.")
