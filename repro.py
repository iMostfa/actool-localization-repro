#!/usr/bin/env python3
"""Compiles Assets.xcassets many times and shows each different Assets.car."""
import collections
import hashlib
import pathlib
import struct
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent


def localization_order(car):
    """Returns the localization names in the order of their blocks in the file."""
    _, index_offset, _, vars_offset, _ = struct.unpack_from(">IIIII", car, 12)

    def block(i):
        offset, length = struct.unpack_from(">II", car, index_offset + 4 + 8 * i)
        return offset, car[offset:offset + length]

    position = vars_offset + 4
    for _ in range(struct.unpack_from(">I", car, vars_offset)[0]):
        index, length = struct.unpack_from(">IB", car, position)
        name = car[position + 5:position + 5 + length]
        position += 5 + length
        if name == b"LOCALIZATIONKEYS":
            tree_offset, _ = block(index)
            _, leaf = block(struct.unpack_from(">I", car, tree_offset + 8)[0])
            count = struct.unpack_from(">H", leaf, 2)[0]
            keys = [block(struct.unpack_from(">II", leaf, 12 + 8 * j)[1]) for j in range(count)]
            return " ".join(key.rstrip(b"\0").decode() for _, key in sorted(keys))
    return "(no localization table)"


def main():
    compiles = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    results = collections.Counter()
    for _ in range(compiles):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run(
                ["xcrun", "actool", "--compile", output, "--platform", "iphonesimulator",
                 "--minimum-deployment-target", "17.0", str(HERE / "Assets.xcassets")],
                check=True, capture_output=True)
            car = (pathlib.Path(output) / "Assets.car").read_bytes()
        results[(hashlib.sha256(car).hexdigest()[:12], localization_order(car))] += 1
    print(f"{compiles} compiles of the same catalog, {len(results)} different Assets.car:")
    for (digest, order), count in results.most_common():
        print(f"  {count:3} x {digest}  block order: {order}")
    sys.exit(0 if len(results) == 1 else 1)


if __name__ == "__main__":
    main()
