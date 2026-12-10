# Functional Reachability Systems v1r4

This is the authoritative public preprint and evidence release for
*Functional Reachability Systems: Architecture Supplies the Family, Data Determine the Function*.

## Included assets

- `TMLR_Functional_Reachability_Systems_Anonymous.pdf`: 16-page manuscript.
- `TMLR_Functional_Reachability_Systems_Reviewer_Package.zip`: compact package with 1,058 verified files and complete manuscript-anchor inputs.
- `TMLR_Functional_Reachability_Systems_Full_Evidence.zip.part01` through `.part04`: bytewise parts of the full archive, containing 1,881 verified files and 484 archived state files.

The four full-evidence parts reconstruct the original ZIP with SHA-256:

```text
285d0d628e6d93aa5e02e9a59ad44d48b304abd3b34ce3b959d2d9333d2b7589
```

Part-level checksums are tracked in `evidence/FULL_EVIDENCE_PARTS_SHA256SUMS.txt`.
The repository script `scripts/join_full_evidence.py` reconstructs and verifies
the archive without altering its contents.

## Validation status

- Reviewer package: PASS, 1,058 files verified.
- Full package: PASS, 1,881 files verified.
- Archived state files: 484.
- Manuscript-anchor recomputation: PASS.
- Machine-local path scan: PASS.
- Checkpoint loading uses `weights_only=True`.
