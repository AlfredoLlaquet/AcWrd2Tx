"""Identify the pinned public samples by header, independently of AcWrd2Tx.

Classification reads only the first 2 KiB of WordDocument. This probe
recognizes the small containers in the collection, not arbitrary Office files.
See docs/corpus.md for the evidence and the limits of these identifications.
"""

from struct import unpack_from


def number(data, offset):
    return unpack_from("<I", data, offset)[0]


def short(data, offset):
    return unpack_from("<H", data, offset)[0]


def word_header(data):
    return sample_stream(data, "WordDocument", 2048)


def sample_stream(data, name, maximum):
    """Follow MS-CFB directory and allocation chains only as far as needed."""
    shift = short(data, 30)
    count = number(data, 44)
    if shift not in (9, 12) or short(data, 32) != 6 or not 1 <= count <= 109:
        raise ValueError("This compound file exceeds the scope of the sample probe.")
    size = 1 << shift

    def sector(index):
        if index + 2 > len(data) // size:
            raise ValueError("The sample ends before the specified sector.")
        return data[(index + 1) * size : (index + 2) * size]

    allocation = b"".join(sector(number(data, 76 + 4 * i)) for i in range(count))

    def chain(index, limit, table=allocation, read=sector):
        seen = set()
        while index != 0xFFFFFFFE and len(seen) < limit:
            if index in seen:
                raise ValueError("The sample repeats a sector.")
            seen.add(index)
            yield read(index)
            index = number(table, 4 * index)

    directory = b"".join(chain(number(data, 48), 64))
    root = directory[:128]
    # Visit siblings of the root's immediate child. Never descend into an embedded object.
    queue = [number(root, 76)]
    seen = set()
    while queue:
        index = queue.pop()
        if index == 0xFFFFFFFF or index in seen:
            continue
        seen.add(index)
        entry = directory[128 * index : 128 * (index + 1)]
        queue.extend([number(entry, 68), number(entry, 72)])
        if entry[66] == 2 and entry.startswith((name + "\0").encode("utf-16le")):
            break
    else:
        raise ValueError(f"The root directory has no {name} stream.")

    length = number(entry, 120)
    first = number(entry, 116)
    limit = min(length, maximum)
    if length >= 4096:
        return b"".join(chain(first, (limit + size - 1) // size))[:limit]
    small_table = b"".join(chain(number(data, 60), 64))
    small_stream = b"".join(chain(number(root, 116), 512))

    def mini_sector(index):
        return small_stream[64 * index : 64 * (index + 1)]

    return b"".join(chain(first, (limit + 63) // 64, small_table, mini_sector))[:limit]


def classify(data):
    """Return family, format revision, evidence level. Never infer the writer."""
    if data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        header = word_header(data)
        signature = header[:4].hex()
        if signature in ("dca56500", "dca56800", "97a66500", "97a66800"):
            return "Word 6/95", signature, "inferred"
        if short(header, 0) != 0xA5EC:
            return "Other compound", signature, "unknown"
        version = short(header, 2)
        if short(header, 10) & 0x8100:
            return "Encrypted Word", f"base 0x{version:04x}", "header only"
        # MS-DOC 2.5.14. A nonempty extension supersedes the version in FibBase.
        position = 34 + 2 * short(header, 32)
        position += 2 + 4 * short(header, position)
        position += 2 + 8 * short(header, position)
        if short(header, position):
            version = short(header, position + 2)
        versions = {193: "97", 217: "2000", 257: "2002", 268: "2003", 274: "2007 binary"}
        if version in versions:
            return "Word 97 and later", versions[version], "header"
        return "Other compound Word", f"0x{version:04x}", "unknown"

    if data[65:73] == b"WDBNMSWD":
        data = data[128:]
    signature = data[:4].hex()
    mac = {"fe320000": "1", "fe340000": "3", "fe37001c": "4", "fe370023": "5/5.1"}
    if signature in mac:
        return "Classic Mac", mac[signature], "inferred"
    if signature in ("9ba52100", "dba52d00"):
        return "Early Windows", "1.x" if signature == "9ba52100" else "2.x", "inferred"
    if data.startswith(bytes.fromhex("31be000000ab0000")) and b".STY" in data[30:96].upper():
        return "DOS Word", "unknown", "inferred"
    return "Control", "unknown", "unclassified"


def block_signatures(data):
    """Fingerprint aligned, nontrivial blocks without saving third-party content."""
    from hashlib import blake2b

    return {
        blake2b(block, digest_size=12).digest()
        for start in range(0, len(data) - 31, 32)
        if len(set(block := data[start : start + 32])) >= 8
    }


def similar_pairs(signatures):
    """Flag substantial byte reuse after removing common container boilerplate."""
    from collections import Counter
    from itertools import combinations

    occurrences = Counter(piece for blocks in signatures.values() for piece in blocks)
    distinctive = {
        name: {piece for piece in blocks if occurrences[piece] <= 8}
        for name, blocks in signatures.items()
    }
    for (left, first), (right, second) in combinations(distinctive.items(), 2):
        overlap = len(first & second)
        if overlap >= 12 and 2 * overlap >= min(len(first), len(second)):
            yield left, right
