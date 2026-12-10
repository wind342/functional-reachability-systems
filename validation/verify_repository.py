"""Verify integrity-critical files tracked by the public repository."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_PDF_SHA256 = "dbda625a8fe803976b9bfe4bc0a1fdbd733d91477ab7dabedb51ba82d2b41cd7"
EXPECTED_FULL_SHA256 = "285d0d628e6d93aa5e02e9a59ad44d48b304abd3b34ce3b959d2d9333d2b7589"
EXPECTED_PARTS = {
    "TMLR_Functional_Reachability_Systems_Full_Evidence.zip.part01": "4c178b1f9aade64aa6e89b55e94e05411212480f8bb3dee71321cbf65d455fa5",
    "TMLR_Functional_Reachability_Systems_Full_Evidence.zip.part02": "0a86deb0e93094bd8d728ac33b159de50877cfb46d754d1f6a78da0a60eb9977",
    "TMLR_Functional_Reachability_Systems_Full_Evidence.zip.part03": "dc37dfc973a1d56a8bafad4619abf3348e1aa60b9e2a562e213a9ce7a19d5209",
    "TMLR_Functional_Reachability_Systems_Full_Evidence.zip.part04": "6a346b48577509d84ffd9f9f9618c80e564eed5a8e7de40a14cdf5c220280138",
}
WINDOWS_ABSOLUTE = re.compile(r"(?i)\b[A-Z]:[\\/][^\\/\r\n{}]+[\\/]")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    pdf = ROOT / "paper" / "Functional_Reachability_Systems.pdf"
    if sha256_file(pdf) != EXPECTED_PDF_SHA256:
        raise AssertionError("paper PDF hash mismatch")

    sums = (ROOT / "evidence" / "RELEASE_SHA256SUMS.txt").read_text(encoding="utf-8")
    current = (ROOT / "evidence" / "CURRENT_SHA256SUMS.txt").read_text(encoding="utf-8")
    if EXPECTED_PDF_SHA256 not in current or EXPECTED_FULL_SHA256 not in sums:
        raise AssertionError("authoritative release hashes missing")

    part_sums = (ROOT / "evidence" / "FULL_EVIDENCE_PARTS_SHA256SUMS.txt").read_text(
        encoding="utf-8"
    )
    for name, expected in EXPECTED_PARTS.items():
        if f"{expected}  {name}" not in part_sums:
            raise AssertionError(f"part checksum missing: {name}")

    validation = json.loads(
        (ROOT / "validation" / "RELEASE_VALIDATION_REPORT.json").read_text(encoding="utf-8")
    )
    if validation.get("status") != "PASS":
        raise AssertionError("release validation status is not PASS")

    scanned = 0
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "artifacts" in path.parts:
            continue
        if path.suffix.lower() not in {".md", ".txt", ".json", ".py", ".tex", ".bib", ".csv"}:
            continue
        text = path.read_text(encoding="utf-8", errors="strict")
        if WINDOWS_ABSOLUTE.search(text):
            raise AssertionError(f"machine-local Windows path in {path.relative_to(ROOT)}")
        scanned += 1

    print(f"PASS: paper SHA-256 verified ({EXPECTED_PDF_SHA256})")
    print("PASS: authoritative release, part hashes, and validation status verified")
    print(f"PASS: {scanned} public text files contain no absolute Windows paths")


if __name__ == "__main__":
    main()
