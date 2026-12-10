"""Reassemble the byte-identical full evidence ZIP from release parts."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


STEM = "TMLR_Functional_Reachability_Systems_Full_Evidence.zip"
EXPECTED_SHA256 = "285d0d628e6d93aa5e02e9a59ad44d48b304abd3b34ce3b959d2d9333d2b7589"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("parts_directory", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    parts = sorted(args.parts_directory.glob(f"{STEM}.part*"))
    if not parts:
        raise SystemExit(f"No {STEM}.part* files found in {args.parts_directory}")

    output = args.output or args.parts_directory / STEM
    with output.open("wb") as target:
        for part in parts:
            with part.open("rb") as source:
                for block in iter(lambda: source.read(8 * 1024 * 1024), b""):
                    target.write(block)

    observed = sha256_file(output)
    if observed != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: {observed}")
    print(f"PASS: reconstructed {output}")
    print(f"SHA-256: {observed}")


if __name__ == "__main__":
    main()
