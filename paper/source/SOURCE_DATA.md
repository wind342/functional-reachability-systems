# Source data map

The architecture-first manuscript uses the validated exact-function evidence
and the registered attention-free full-state language runs listed below.

## Exact vector architecture

- Prototype topology: `output/segmented_serial_pfh_v1/registered_v1/`
- PH density: `output/ph_density_scaling_v1/parallel_v1/`
- Rank compression: `output/ph_density_scaling_v1/compression_parallel_v1/`
- Optimizer residence: `output/ph_density_scaling_v1/stability_parallel_v1/`
- Equal-state residual controls: `output/ph_vs_traditional_v1/parallel_v1/`
- Fixed-operation ablation: `output/ph_minimal_f_v1/parallel_v1/`
- Isolated cost: `output/ph_vs_traditional_v1/isolated_cost_v1/`
- Standalone validator: `manuscript/neural_architecture_functional_reachability_v1/VALIDATION_REPORT.json`

## Attention-free full-state language

- Initial from-scratch FRS run: `output/frs_long_context_david_goliath_v1/pilot/seed_101/full_state_ph/RESULT.json`
- Residence continuation: `output/frs_long_context_david_goliath_v1/residence_controller_v1/seed_101/full_state_ph/RESULT.json`
- One-million-distinct-constraint continuation: `output/frs_long_context_david_goliath_v1/constraint_exposure_v1/seed_101/full_state_ph/RESULT.json`
- Five-million-distinct-constraint continuation: `output/frs_1p446m_vs_pythia_v1/frs_5m_continuation/RESULT.json`
- Random 113.8M dense control: `output/frs_1p446m_vs_113m_transformer_v1/registered/seed_101/transformer_113m/RESULT.json`
- Random 1.02B sparse control: `output/frs_1p446m_vs_sparse_1b_v1/registered/seed_101/RESULT.json`
- Full-state implementation and frozen design: `experiments/frs_long_context_david_goliath_v1/runner.py`, `experiments/frs_long_context_david_goliath_v1/PROTOCOL_FREEZE.md`

## One-hundred-million-constraint stress continuation

- Authoritative result: `output/frs_100m_constraint_stress_v1/registered/RESULT.json`
- Independent validation: `output/frs_100m_constraint_stress_v1/registered/VALIDATION_REPORT.json`
- Checkpoint and file manifest: `output/frs_100m_constraint_stress_v1/registered/SHA256_MANIFEST.json`
- Frozen protocol: `experiments/frs_100m_constraint_stress_v1/PROTOCOL_FREEZE.md`
- Recorded 30M amendment: `experiments/frs_100m_constraint_stress_v1/PROTOCOL_AMENDMENT_20261207.md`
- Recorded implementation correction: `experiments/frs_100m_constraint_stress_v1/PROTOCOL_IMPLEMENTATION_CORRECTION_20261208.md`

## Reach1 cross-domain and joint-pool continuations

- E2E-only result: `output/frs_reach1_cross_domain_v1/registered/RESULT.json`
- E2E-only validation: `output/frs_reach1_cross_domain_v1/registered/VALIDATION_REPORT.json`
- E2E-only protocol: `experiments/frs_reach1_cross_domain_v1/PROTOCOL_FREEZE.md`
- Joint-pool result: `output/frs_reach1_joint_replay_v1/registered/RESULT.json`
- Joint-pool validation: `output/frs_reach1_joint_replay_v1/registered/VALIDATION_REPORT.json`
- Joint-pool protocol: `experiments/frs_reach1_joint_replay_v1/PROTOCOL_FREEZE.md`
- Recomputed comparison: `output/frs_reach1_joint_replay_v1/COMPARISON.json`

## Reach1-to-Reach2 upgrade and constraint routing

- Rank-16 block-summary continuation: `output/frs_parallel_prefix_language_continuation_20m_v1/RESULT.json`
- Rank-16 block-summary audit: `output/frs_parallel_prefix_language_continuation_20m_v1/VALIDATION_REPORT.json`
- Information-preserving multiscale result: `output/frs_information_preserving_multiscale_v3/RESULT.json`
- Information-preserving multiscale audit: `output/frs_information_preserving_multiscale_v3/VALIDATION_REPORT.json`
- Reach1.5 100M continuation: `output/frs_information_preserving_continuation_100m_v1/RESULT.json`
- Reach1.5 continuation audit: `output/frs_information_preserving_continuation_100m_v1/VALIDATION_REPORT.json`
- Reach1.5 selected-checkpoint replay: `output/frs_information_preserving_continuation_100m_v1/CHECKPOINT_REPLAY.json`
- Token-base result: `output/frs_subword_interface_v1/registered/RESULT.json`
- Token-base independent audit: `output/frs_subword_interface_v1/registered/FINAL_AUDIT.json`
- Token-base corpus and tokenizer manifest: `output/frs_subword_interface_v1/corpus/TOKENIZED_CORPUS_MANIFEST.json`
- Token-base frozen protocol: `experiments/frs_subword_interface_v1/PROTOCOL_FREEZE.md`
- Compact token-interface result: `output/frs_compact_token_reachability_v1/pilot/RESULT.json`
- Compact token-interface audit: `output/frs_compact_token_reachability_v1/pilot/VALIDATION_REPORT.json`
- Compact token-interface report: `output/frs_compact_token_reachability_v1/REPORT.md`
- Fixed-distance terminal PH result: `output/frs_terminal_pfh_lookup_v1/formal/RESULT.json`
- Cumulative-prefix terminal PH result: `output/frs_terminal_cumsum_pfh_v1/formal/RESULT.json`
- Negative-intervention comparison and audit: `output/frs_terminal_lookup_comparison_v1/REPORT.md`, `output/frs_terminal_lookup_comparison_v1/FINAL_AUDIT.json`
- Multi-seed routed-path result: `output/frs_language_constraint_route_pfh_v2/formal/RESULT.json`
- Multi-seed independent audit: `output/frs_language_constraint_route_pfh_v2/formal/VALIDATION_REPORT.json`
- Model composition and checkpoint hashes: `output/frs_language_constraint_route_pfh_v2/MODEL_COMPOSITION.json`
- Frozen protocol: `experiments/frs_language_constraint_route_pfh_v2/PROTOCOL_FREEZE.md`
- Verified loader: `experiments/frs_language_constraint_route_pfh_v2/load_supported.py`

The first three figure-source table sets are byte-identical copies from the
validated exact-function manuscript.  Figure 4 is rebuilt from the three JSON
result files above; `figure_data/fig4_scale.csv` records the copied values.
Figure 5 is rebuilt directly from the authoritative stress result and validation
report. `figure_data/fig5_100m_trace.csv` preserves the initial state plus all
122 chronological evaluations; `figure_data/fig5_100m_replays.csv` preserves
all eight same-state matched replay comparisons.

Figure 6 is a source-level architecture map generated by
`figures/build_fig6_reach_evolution.py`. Its labels follow the Reach1,
Reach1.5, and Reach2 definitions in `main.tex` and the frozen protocol files
listed above. Figure 7 is generated by
`figures/build_fig7_constraint_reverse_lookup.py` directly from the three
historical-operation result ledgers. The script recomputes the three-seed
median exhaustive-test BPB for each historical arm and its matched local arm.
`figure_data/fig7_constraint_reverse_lookup.csv` stores the plotted values;
`figure_data/fig7_constraint_reverse_lookup_provenance.json` stores source
paths, SHA-256 hashes, and the stated transformation.

Table `tab:reach2-compression` uses the compact pilot's selected endpoint and
the direct token interface's 20,480,000-target trace row. The manuscript
validator recomputes both rows, including parameters, constraints, wall time,
BPB, top-1, and the compact system's improvement from initialization.

## Data-determination sequence

- Instruction-region tag intervention: `output/reach_tinystories_instruction_tag_v12/`
- Counterfactual instruction coordinate summary: `output/reach_tinystories_counterfactual_coordinate_v13/SUMMARY.json`
- Continued ordinary held-out exam: `output/reach_tinystories_normal_exam_v14/SUMMARY.json`
- Function-designed story scaling: `output/reach_tinystories_constraint_scaling_v23/formal_seed_101/RESULT.json`
- Separate equal anchors: `output/reach_tinystories_equalized_constraints_v24/formal_seed_101/RESULT.json`
- Difficulty-weighted anchors: `output/reach_tinystories_difficulty_weighted_constraints_v25/formal_seed_101/RESULT.json`
- Mechanical repetition control: `output/reach_tinystories_balanced_constraint_density_v26/formal_seed_101/RESULT.json`
- Minimal functional bridges: `output/reach_tinystories_minimal_function_bridges_v27/formal_seed_101/RESULT.json`
- Matched-width full-factorial result: `output/reach_tinystories_matched_width_v33/`
- Pretrained-state relearning result: `output/reach_tinystories_pretrained_relearn_v34/`
- Finite-objective place diagnostic: `output/reach_tinystories_v40_place_diagnostic_v1/DIAGNOSTIC.json`
- Readout-scoped balanced constraints: `output/reach_tinystories_balanced_joint_constraints_v41/seed_101/RESULT.json`
- Independent v41 validation: `output/reach_tinystories_balanced_joint_constraints_v41/VALIDATION.json`
- Matched-decoder surface replay: `output/reach_tinystories_surface_constraint_replay_v42/RESULT.json`
- Independent replay validation: `output/reach_tinystories_surface_constraint_replay_v42/VALIDATION.json`

Figure 8 is generated by `figures/build_fig8_data_determination.py`. The script
reads the archived JSON ledgers directly and writes three plotted tables:
`figure_data/fig8_instruction_switch.csv`,
`figure_data/fig8_constraint_ladder.csv`, and
`figure_data/fig8_full_factorial_trajectories.csv`. Panel A shows cross-seed
medians for one common instruction-switch diagnostic. Panel B shows distinct
data interventions and does not connect them as one trajectory. Panel C plots
complete registered trajectories from the matched full-factorial pool.

Table `tab:controlled-freedom` uses the v40 diagnostic, the v41 balanced
constraint result, and the v42 no-training replay. The manuscript validator
recomputes the v40 opening counts from archived generations, checks the v41
generation rates and exact-span endpoints, and verifies the v42 matched-decoder
surface counts and 32-token semantic readout.
