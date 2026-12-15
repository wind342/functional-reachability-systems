# Functional Reachability Systems

> **A function-first learning-system paradigm beyond parameter-centric neural networks.**

**Architecture Supplies the Family, Data Determine the Function**

[Read the paper](paper/Functional_Reachability_Systems.pdf) · [Read the 16-paper collected portfolio](paper/Functional_Reachability_Collected_Portfolio_16_Papers.pdf) · [Claim–evidence matrix](evidence/CLAIM_EVIDENCE_MATRIX.md) · [Current paper and supplement](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r7-supplement) · [Base evidence](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r4)

![Functional Reachability Systems from Reach1 to Reach2](assets/reach_evolution.png)

Learning has three distinct objects:

1. the functions an architecture can reach;
2. the functions left compatible with its jointly active data;
3. the trajectory produced by optimization.

This repository releases the manuscript, source, frozen protocols, run-level evidence, checkpoints, validation scripts, and cryptographic manifests for **Functional Reachability Systems (FRS)**. FRS repeats complete paired transformations

\[
x_{i+1}=x_i+H_i(F_i(P_i(x_i)))
\]

around fixed zero-parameter nonlinear separators. Capability is evaluated only at registered functional readouts of the complete system.

## Main results

- With initialization, data, optimizer, and **6,989 trainable parameters** matched, an elementwise FRS crosses and stably retains every margin of a 2,197-target modular function in **10/10 seeds**; two residual organizations do so in **0/20**.
- Reach2 processes **310.8 million** next-token constraints from random initialization in **21.41 minutes**. A 3,840-parameter constraint-addressed path improves median exhaustive-test BPB from **1.7282 to 1.6868** in **3/3 seeds**.
- An instruction tag produces **0/5** complete required-word capabilities when the response prefix makes it dispensable. Counterfactual target pairing gives **100% instruction switching** in every seed and **98.05%** median held-out accuracy.
- In natural-story generation, scale alone gives **3/64** complete readouts and mechanical repetition gives **12/64**; a full factorial constraint pool gives **64/64**.
- With architecture and language-state initialization fixed, a readout-scoped balanced pool gives **128/128** place control, **124/128** joint opening control, and **15** opening forms.
- A registered 2×2 architecture–data factorial isolates the conjunction: only Reach2 under the four-operation functional pool acquires the new capability while retaining the old one in **3/3 seeds**.

- An unchanged 2.044M-parameter model completes **7,316/7,316** specified CFQ queries. Without further training it gives **256/256** on new attribute orders, **252/256** on new action combinations, and **42/256** on entity rebinding. [Probe details](evidence/cfq_supplement/RESULTS.md).

The evidence supports a three-part decomposition:

> Architecture supplies the reachable family. Data determine the surviving function. Optimization finds and stabilizes it.

## Repository map

```text
paper/
  Functional_Reachability_Systems.pdf
  source/                         LaTeX, figures, figure data, validators
evidence/
  CLAIM_EVIDENCE_MATRIX.md        Claim-to-file routes
  RELEASE_SHA256SUMS.txt          Authoritative release hashes
validation/
  requirements.lock              Reproduction environment ledger
  verify_repository.py           Repository-integrity checks
scripts/
  join_full_evidence.py           Reassemble release parts losslessly
```

## Current manuscript and supplementary evidence

The repository PDF is the **22-page manuscript**. Release
[`v1r7-supplement`](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r7-supplement) contains the updated PDF and a **72.17 MB**
CFQ supplement with 148 files, complete generated outputs, three checkpoints,
and standalone verification and GPU inference scripts. It adds functional
construction and generalization evidence to the existing base release.

The v1r4 reviewer and full archives remain byte-for-byte unchanged. Their embedded
PDF is the historical 16-page version; use the repository PDF or the new release
for the current manuscript. Checksums for the new assets are in
`evidence/CURRENT_SHA256SUMS.txt`.

## Base evidence release

Release [`v1r4`](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r4) contains:

- the 16-page manuscript;
- the compact reviewer package: **1,058 verified files**;
- the full evidence archive, split into release-safe parts: **1,881 verified files** and **484 archived state files**;
- SHA-256 checksums for the manuscript, reviewer package, complete archive, and every archive part.

The full archive is split only for transport. Reassemble it without decompression:

```bash
python scripts/join_full_evidence.py /path/to/downloaded/parts
```

The reconstructed ZIP must have SHA-256:

```text
285d0d628e6d93aa5e02e9a59ad44d48b304abd3b34ce3b959d2d9333d2b7589
```

## Verification

Verify the tracked manuscript and repository metadata:

```bash
python validation/verify_repository.py
```

After downloading and extracting the reviewer package, run from its root:

```bash
python verify_package.py
python manuscript/functional_reachability_systems_v3/validate_manuscript.py
```

These checks recompute manuscript anchors from copied run-level outputs, verify package manifests, and safely load archived checkpoints with `weights_only=True`.

## Citation

This is a public preprint and evidence release. Until a venue record is available, cite the title and this repository URL.

## Release status

`v1r7-supplement` contains the current manuscript and added CFQ evidence; `v1r4` remains the base evidence archive. Failed runs, transient crossings, restored states, exhausted budgets, and negative controls remain in their registered evidence cells.
Paper, code, registered experiments, and auditable evidence for Functional Reachability Systems.
