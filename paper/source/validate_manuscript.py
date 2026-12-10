from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from statistics import median
from validate_functional_training import validate as validate_functional_training


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER6 = HERE.parent / "neural_architecture_functional_reachability_v1"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def load(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def close(actual: float, expected: float, tolerance: float = 1e-9) -> bool:
    return abs(actual - expected) <= tolerance


def main() -> None:
    exact_report = PAPER6 / "VALIDATION_REPORT.json"
    require(exact_report.is_file(), "missing exact-function validation report")
    require(load(exact_report).get("status") == "PASS", "exact-function source did not pass")

    copied_tables = {
        "fig1_matched_architectures.csv": PAPER6 / "figure_data/fig1_matched_architectures.csv",
        "fig1_topology_prototype.csv": PAPER6 / "figure_data/fig1_topology_prototype.csv",
        "fig2_density.csv": PAPER6 / "figure_data/fig2_density.csv",
        "fig2_rank_compression.csv": PAPER6 / "figure_data/fig2_rank_compression.csv",
        "fig2_stability.csv": PAPER6 / "figure_data/fig2_stability.csv",
        "fig3_isolated_cost.csv": PAPER6 / "figure_data/fig3_isolated_cost.csv",
        "fig3_separator_ablation.csv": PAPER6 / "figure_data/fig3_separator_ablation.csv",
    }
    table_hashes = {}
    for copied_name, source in copied_tables.items():
        copied = HERE / "figure_data" / copied_name
        require(copied.is_file() and source.is_file(), f"missing figure data: {copied_name}")
        require(sha256(copied) == sha256(source), f"figure data differs from source: {copied_name}")
        table_hashes[copied_name] = sha256(copied)

    source_files = {
        "frs_5m": ROOT / "output/frs_1p446m_vs_pythia_v1/frs_5m_continuation/RESULT.json",
        "dense_113m": ROOT / "output/frs_1p446m_vs_113m_transformer_v1/registered/seed_101/transformer_113m/RESULT.json",
        "sparse_1b": ROOT / "output/frs_1p446m_vs_sparse_1b_v1/registered/seed_101/RESULT.json",
        "stress_100m": ROOT / "output/frs_100m_constraint_stress_v1/registered/RESULT.json",
        "reach1_e2e_only": ROOT / "output/frs_reach1_cross_domain_v1/registered/RESULT.json",
        "reach1_joint_pool": ROOT / "output/frs_reach1_joint_replay_v1/registered/RESULT.json",
        "reach2_block_summary": ROOT / "output/frs_parallel_prefix_language_continuation_20m_v1/RESULT.json",
        "reach2_information_preserving": ROOT / "output/frs_information_preserving_multiscale_v3/RESULT.json",
        "reach15_continuation": ROOT / "output/frs_information_preserving_continuation_100m_v1/RESULT.json",
        "reach2_base": ROOT / "output/frs_subword_interface_v1/registered/RESULT.json",
        "reach2_corpus": ROOT / "output/frs_subword_interface_v1/corpus/TOKENIZED_CORPUS_MANIFEST.json",
        "reach2_compact": ROOT / "output/frs_compact_token_reachability_v1/pilot/RESULT.json",
        "reach2_dyadic": ROOT / "output/frs_terminal_pfh_lookup_v1/formal/RESULT.json",
        "reach2_cumsum": ROOT / "output/frs_terminal_cumsum_pfh_v1/formal/RESULT.json",
        "reach2_route": ROOT / "output/frs_language_constraint_route_pfh_v2/formal/RESULT.json",
        "instruction_counterfactual": ROOT / "output/reach_tinystories_counterfactual_coordinate_v13/SUMMARY.json",
        "instruction_continuation": ROOT / "output/reach_tinystories_normal_exam_v14/SUMMARY.json",
        "factorial_compact": ROOT / "output/reach_tinystories_matched_width_v33/compact_w56/seed_101/RESULT.json",
        "factorial_wide": ROOT / "output/reach_tinystories_matched_width_v33/wide_w192/seed_101/RESULT.json",
        "factorial_pretrained": ROOT / "output/reach_tinystories_pretrained_relearn_v34/pretrained_w192/seed_101/RESULT.json",
        "factorial_old_capability": ROOT / "output/reach_tinystories_pretrained_relearn_v34/OLD_CAPABILITY_REPORT.json",
        "finite_objective_v40": ROOT / "output/reach_tinystories_finite_objective_closure_v40/seed_101/RESULT.json",
        "place_diagnostic_v40": ROOT / "output/reach_tinystories_v40_place_diagnostic_v1/DIAGNOSTIC.json",
        "balanced_constraints_v41": ROOT / "output/reach_tinystories_balanced_joint_constraints_v41/seed_101/RESULT.json",
        "balanced_validation_v41": ROOT / "output/reach_tinystories_balanced_joint_constraints_v41/VALIDATION.json",
        "surface_replay_v42": ROOT / "output/reach_tinystories_surface_constraint_replay_v42/RESULT.json",
        "surface_validation_v42": ROOT / "output/reach_tinystories_surface_constraint_replay_v42/VALIDATION.json",
        "decomposition_factorial": ROOT / "output/reach2_architecture_data_factorial_v1/registered/SUMMARY.json",
    }
    results = {name: load(path) for name, path in source_files.items()}
    with (HERE / "figure_data/fig4_scale.csv").open(newline="", encoding="utf-8") as handle:
        rows = {row["system"]: row for row in csv.DictReader(handle)}

    dense_best = min(results["dense_113m"]["trace"], key=lambda row: row["bpb"])
    sparse_best = min(results["sparse_1b"]["trace"], key=lambda row: row["bpb"])
    expected = {
        "Full-state P-F-H": {
            "trainable_parameters": results["sparse_1b"]["frs_parameters"],
            "distinct_constraints": results["frs_5m"]["best_new_constraints"],
            "training_seconds": results["frs_5m"]["best"]["training_wall_sec"],
            "best_bpb": results["frs_5m"]["best"]["heldout_bpb"],
            "top1_at_best_bpb": results["frs_5m"]["best"]["heldout_top1"],
        },
        "Dense Transformer": {
            "trainable_parameters": results["dense_113m"]["parameters"],
            "distinct_constraints": results["dense_113m"]["trace"][-1]["distinct_constraints"],
            "training_seconds": results["dense_113m"]["final"]["training_elapsed_sec"],
            "best_bpb": dense_best["bpb"],
            "top1_at_best_bpb": dense_best["top1"],
        },
        "Sparse 1B": {
            "trainable_parameters": results["sparse_1b"]["parameters"],
            "distinct_constraints": results["sparse_1b"]["trace"][-1]["distinct_constraints"],
            "training_seconds": results["sparse_1b"]["final"]["training_elapsed_sec"],
            "best_bpb": sparse_best["bpb"],
            "top1_at_best_bpb": sparse_best["top1"],
        },
    }
    for system, values in expected.items():
        require(system in rows, f"missing scale row: {system}")
        for field, value in values.items():
            actual = float(rows[system][field])
            require(close(actual, float(value)), f"scale value mismatch: {system} {field}")

    stress_validation_path = (
        ROOT / "output/frs_100m_constraint_stress_v1/registered/VALIDATION_REPORT.json"
    )
    stress_validation = load(stress_validation_path)
    stress = results["stress_100m"]
    require(stress.get("status") == "TARGET_COMPLETE", "100M stress target incomplete")
    require(stress.get("target_constraints") == 100_000_000, "wrong stress target")
    require(stress.get("attempted_constraints") == 122_000_000, "wrong attempted count")
    require(len(stress.get("trace", [])) == 122, "wrong stress trace length")
    require(
        stress_validation.get("status")
        == "VALIDATED_WITH_DISCLOSED_PROTOCOL_DEVIATION",
        "unexpected stress validation status",
    )
    require(stress_validation.get("matched_replays_improved") == 7, "wrong replay count")
    require(
        stress_validation.get("nonconsecutive_trigger_brakes") == [4],
        "wrong disclosed trigger deviation",
    )
    require(
        all(row.get("safe_weights_only_load") for row in stress_validation["checkpoint_safe_loads"]),
        "a stress checkpoint did not safe-load",
    )

    with (HERE / "figure_data/fig5_100m_trace.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        stress_rows = list(csv.DictReader(handle))
    require(len(stress_rows) == 123, "wrong copied stress row count")
    require(close(float(stress_rows[0]["wiki_bpb"]), stress["initial"]["wiki"]["bpb"]),
            "stress initial BPB mismatch")
    require(close(float(stress_rows[-1]["wiki_bpb"]), stress["trace"][-1]["wiki"]["bpb"]),
            "stress terminal BPB mismatch")
    require(close(float(stress_rows[-1]["ag_top1"]), stress["trace"][-1]["ag_news"]["top1"]),
            "stress terminal AG top-1 mismatch")

    with (HERE / "figure_data/fig5_100m_replays.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        replay_rows = list(csv.DictReader(handle))
    require(len(replay_rows) == 8, "wrong copied replay row count")
    require(sum(row["improved"] == "True" for row in replay_rows) == 7,
            "wrong copied replay improvement count")

    reach_only = results["reach1_e2e_only"]
    reach_joint = results["reach1_joint_pool"]
    reach_validations = {
        "e2e_only": ROOT / "output/frs_reach1_cross_domain_v1/registered/VALIDATION_REPORT.json",
        "joint_pool": ROOT / "output/frs_reach1_joint_replay_v1/registered/VALIDATION_REPORT.json",
    }
    for name, path in reach_validations.items():
        require(load(path).get("status") == "PASS", f"Reach1 {name} validation did not pass")
    require(reach_only.get("status") == "TARGET_COMPLETE", "E2E-only continuation incomplete")
    require(reach_joint.get("status") == "TARGET_COMPLETE", "joint-pool continuation incomplete")
    require(reach_only["source_sha256"] == reach_joint["source_sha256"],
            "Reach1 source checkpoints differ")
    for suite in ("e2e", "wiki", "ag_news"):
        require(reach_only["baseline"][suite] == reach_joint["baseline"][suite],
                f"Reach1 {suite} baseline readouts differ")
    require(reach_only["accepted_constraints"] == 5_000_000,
            "wrong E2E-only accepted count")
    require(reach_joint["accepted_e2e_constraints"] == 5_000_000,
            "wrong joint-pool E2E count")
    require(reach_joint["accepted_wiki_replay"] == 1_250_000,
            "wrong joint-pool WikiText count")
    require(reach_joint["accepted_ag_replay"] == 1_250_000,
            "wrong joint-pool AG News count")

    with (HERE / "figure_data/tab_reach1_constraint_pool.csv").open(
        newline="", encoding="utf-8"
    ) as handle:
        reach_rows = {row["condition"]: row for row in csv.DictReader(handle)}
    reach_expected = {
        "Reach1 start": reach_only["baseline"],
        "E2E only": reach_only["selected"],
        "Joint pool": reach_joint["selected"],
    }
    reach_fields = {
        "e2e_top1": ("e2e", "top1"),
        "wiki_top1": ("wiki", "top1"),
        "ag_top1": ("ag_news", "top1"),
        "e2e_bpb": ("e2e", "bpb"),
        "wiki_bpb": ("wiki", "bpb"),
        "ag_bpb": ("ag_news", "bpb"),
    }
    for condition, source in reach_expected.items():
        require(condition in reach_rows, f"missing Reach1 table row: {condition}")
        for field, (suite, metric) in reach_fields.items():
            require(close(float(reach_rows[condition][field]), float(source[suite][metric])),
                    f"Reach1 table mismatch: {condition} {field}")

    wiki_no_replay_drop = reach_only["baseline"]["wiki"]["top1"] - reach_only["selected"]["wiki"]["top1"]
    wiki_joint_drop = reach_joint["baseline"]["wiki"]["top1"] - reach_joint["selected"]["wiki"]["top1"]
    ag_no_replay_drop = reach_only["baseline"]["ag_news"]["top1"] - reach_only["selected"]["ag_news"]["top1"]
    ag_joint_drop = reach_joint["baseline"]["ag_news"]["top1"] - reach_joint["selected"]["ag_news"]["top1"]
    require(close(1.0 - wiki_joint_drop / wiki_no_replay_drop, 0.6455142231947484),
            "wrong WikiText prevented-loss fraction")
    require(close(1.0 - ag_joint_drop / ag_no_replay_drop, 0.9031657355679702),
            "wrong AG News prevented-loss fraction")

    reach2_block_summary = results["reach2_block_summary"]
    reach2_information_preserving = results["reach2_information_preserving"]
    reach15_continuation = results["reach15_continuation"]
    reach2_base = results["reach2_base"]
    reach2_corpus = results["reach2_corpus"]
    reach2_compact = results["reach2_compact"]
    reach2_dyadic = results["reach2_dyadic"]
    reach2_cumsum = results["reach2_cumsum"]
    reach2_route = results["reach2_route"]
    reach2_paths = {
        "block_summary_audit": ROOT / "output/frs_parallel_prefix_language_continuation_20m_v1/VALIDATION_REPORT.json",
        "information_preserving_audit": ROOT / "output/frs_information_preserving_multiscale_v3/VALIDATION_REPORT.json",
        "reach15_continuation_audit": ROOT / "output/frs_information_preserving_continuation_100m_v1/VALIDATION_REPORT.json",
        "reach15_checkpoint_replay": ROOT / "output/frs_information_preserving_continuation_100m_v1/CHECKPOINT_REPLAY.json",
        "base_audit": ROOT / "output/frs_subword_interface_v1/registered/FINAL_AUDIT.json",
        "compact_audit": ROOT / "output/frs_compact_token_reachability_v1/pilot/VALIDATION_REPORT.json",
        "lookup_audit": ROOT / "output/frs_terminal_lookup_comparison_v1/FINAL_AUDIT.json",
        "route_audit": ROOT / "output/frs_language_constraint_route_pfh_v2/formal/VALIDATION_REPORT.json",
        "composition": ROOT / "output/frs_language_constraint_route_pfh_v2/MODEL_COMPOSITION.json",
    }
    reach2_support = {name: load(path) for name, path in reach2_paths.items()}
    require(reach2_support["block_summary_audit"].get("status") == "PASS",
            "Reach2 block-summary audit did not pass")
    require(reach2_support["information_preserving_audit"].get("status") == "PASS",
            "Reach2 information-preserving audit did not pass")
    require(reach2_support["reach15_continuation_audit"].get("status") == "PASS",
            "Reach1.5 continuation audit did not pass")
    require(reach2_support["reach15_checkpoint_replay"].get("status") == "PASS",
            "Reach1.5 checkpoint replay did not pass")
    require(reach2_support["base_audit"].get("status") == "PASS",
            "Reach2 base audit did not pass")
    require(reach2_support["compact_audit"].get("status") == "PASS",
            "Reach2 compact-interface audit did not pass")
    require(reach2_support["lookup_audit"].get("status") == "PASS",
            "Reach2 negative lookup audit did not pass")
    require(reach2_support["route_audit"].get("status") == "PASS",
            "Reach2 route audit did not pass")
    require(reach2_support["composition"].get("status") == "SUPPORTED",
            "Reach2 composition is not supported")
    require(reach2_block_summary.get("status") == "TARGET_COMPLETE",
            "block-summary continuation incomplete")
    require(reach2_block_summary.get("parameters") == 824_064,
            "wrong block-summary parameters")
    require(reach2_block_summary.get("target_total_constraints") == 20_000_000,
            "wrong block-summary target count")
    require(close(reach2_block_summary["selected"]["aggregate"]["bpb"],
                  3.0613104474148902), "wrong block-summary BPB")
    require(close(reach2_block_summary.get("wall_sec"), 881.1565162000479),
            "wrong block-summary wall time")
    require(reach2_information_preserving.get("status") == "TARGET_COMPLETE",
            "information-preserving continuation incomplete")
    require(reach2_information_preserving.get("parameters") == 381_184,
            "wrong information-preserving parameters")
    require(reach2_information_preserving["selected"]["accepted_constraints"] == 18_432_000,
            "wrong information-preserving selected count")
    require(close(reach2_information_preserving["selected"]["full"]["bpb"],
                  2.3625492859129342), "wrong information-preserving BPB")
    require(close(reach2_information_preserving.get("wall_sec"), 88.90207790001296),
            "wrong information-preserving wall time")
    reach1_20m = next(
        row for row in results["stress_100m"]["trace"]
        if row["accepted_constraints"] == 20_000_000
    )
    reach1_100m = [
        row for row in results["stress_100m"]["trace"]
        if row["accepted_constraints"] == 100_000_000
    ][-1]
    reach15_26624m = next(
        row for row in reach15_continuation["trace"]
        if row["accepted_constraints"] == 26_624_000
    )
    reach15_9216m = next(
        row for row in reach15_continuation["trace"]
        if row["accepted_constraints"] == 92_160_000
    )
    require(close(reach1_20m["wiki"]["bpb"], 2.7023342117166655),
            "wrong Reach1 20M BPB")
    require(close(reach1_20m["wall_sec"], 3648.216889400006),
            "wrong Reach1 20M wall time")
    require(close(reach1_100m["wiki"]["bpb"], 2.345260719512406),
            "wrong Reach1 100M BPB")
    require(reach15_continuation.get("status") == "TARGET_COMPLETE",
            "Reach1.5 continuation incomplete")
    require(reach15_continuation.get("parameters") == 381_184,
            "wrong Reach1.5 parameters")
    require(close(reach15_26624m["full"]["bpb"], 2.3078989010003217),
            "wrong Reach1.5 first-pass BPB")
    require(reach15_26624m["full"]["bpb"] < reach1_100m["wiki"]["bpb"],
            "Reach1.5 did not pass Reach1 100M endpoint")
    require(close(reach15_9216m["full"]["bpb"], 2.138125883952206),
            "wrong Reach1.5 selected BPB")
    require(close(
        reach2_information_preserving["trace"][-2]["wall_sec"]
        + reach15_26624m["wall_sec"],
        115.27996510002728,
    ), "wrong Reach1.5 cumulative first-pass time")
    require(reach2_corpus.get("status") == "PASS", "Reach2 corpus manifest did not pass")
    require(
        reach2_corpus.get("source_dataset") == "Salesforce/wikitext:wikitext-103-raw-v1",
        "wrong Reach2 source dataset",
    )
    require(reach2_corpus.get("vocab_size") == 4_096, "wrong Reach2 vocabulary size")
    require(
        reach2_corpus["tokenizer"].get("type") == "reversible-byte-level-BPE"
        and reach2_corpus["tokenizer"].get("normalizer") is None
        and reach2_corpus["tokenizer"].get("add_prefix_space") is False,
        "wrong Reach2 tokenizer construction",
    )
    expected_split_tokens = {
        "train": 155_397_534,
        "validation": 325_248,
        "test": 371_837,
    }
    for split, expected_tokens in expected_split_tokens.items():
        ledger = reach2_corpus["splits"][split]
        require(ledger.get("tokens") == expected_tokens, f"wrong Reach2 {split} token count")
        require(
            ledger.get("decoded_sha256") == ledger.get("source_sha256"),
            f"Reach2 {split} does not decode to its source bytes",
        )
    require(reach2_base.get("status") == "TARGET_COMPLETE", "Reach2 base incomplete")
    require(reach2_base.get("parameters") == 729_088, "wrong Reach2 base parameters")
    require(reach2_base.get("target_tokens") == 310_795_068, "wrong Reach2 base targets")
    require(close(reach2_base.get("wall_sec"), 1284.4324292999809),
            "wrong Reach2 base wall time")
    reach2_direct_2048m = next(
        row for row in reach2_base["trace"]
        if row["accepted_tokens"] == 20_480_000
    )
    require(reach2_compact.get("status") == "TARGET_COMPLETE",
            "Reach2 compact-interface run incomplete")
    require(reach2_compact.get("adjudication") == "NOT_SUPPORTED",
            "unexpected compact-interface adjudication")
    require(reach2_compact.get("parameters") == 348_160,
            "wrong compact-interface parameter count")
    require(reach2_compact.get("target_tokens") == 20_480_000,
            "wrong compact-interface target count")
    require(close(reach2_compact["initial"]["bpb"], 3.5631730032196214),
            "wrong compact-interface initial BPB")
    require(close(reach2_compact["selected"]["bpb"], 2.6248961036511282),
            "wrong compact-interface selected BPB")
    require(close(reach2_compact["selected"]["token_top1"], 0.11876789898463942),
            "wrong compact-interface top-1")
    require(close(reach2_compact["trace"][-1]["wall_sec"], 82.10327419999521),
            "wrong compact-interface wall time")
    require(close(reach2_direct_2048m["bpb"], 1.96091265484164),
            "wrong direct-interface matched BPB")
    require(close(reach2_direct_2048m["token_top1"], 0.19738105311116896),
            "wrong direct-interface matched top-1")
    require(close(reach2_direct_2048m["wall_sec"], 83.61144790000981),
            "wrong direct-interface matched wall time")
    require(reach2_dyadic.get("status") == "TARGET_COMPLETE", "dyadic lookup incomplete")
    require(reach2_cumsum.get("status") == "TARGET_COMPLETE", "cumulative lookup incomplete")
    require(reach2_dyadic["adjudication"]["status"] == "NOT_SUPPORTED",
            "unexpected dyadic adjudication")
    require(reach2_cumsum["adjudication"]["status"] == "NOT_SUPPORTED",
            "unexpected cumulative adjudication")
    require(reach2_dyadic["adjudication"]["seeds_passing_both_long_distance_directions"] == 1,
            "wrong dyadic pass count")
    require(reach2_cumsum["adjudication"]["seeds_passing_both_long_distance_directions"] == 0,
            "wrong cumulative pass count")
    require(all(arm["target_tokens"] == 10_240_000 for arm in reach2_dyadic["arms"]),
            "wrong dyadic target count")
    require(all(arm["target_tokens"] == 10_240_000 for arm in reach2_cumsum["arms"]),
            "wrong cumulative target count")

    def test_bpb(result, mode):
        return median(
            arm["exhaustive_test"]["bpb"]
            for arm in result["arms"]
            if arm["mode"] == mode
        )

    reach2_upgrade_values = {
        "dyadic_local": test_bpb(reach2_dyadic, "local_pfh"),
        "dyadic": test_bpb(reach2_dyadic, "dyadic_pfh"),
        "cumsum_local": test_bpb(reach2_cumsum, "local_cumsum"),
        "cumsum": test_bpb(reach2_cumsum, "cumsum_pfh"),
    }
    require(round(reach2_upgrade_values["dyadic_local"], 4) == 1.7273,
            "wrong dyadic local test BPB")
    require(round(reach2_upgrade_values["dyadic"], 4) == 1.7270,
            "wrong dyadic test BPB")
    require(round(reach2_upgrade_values["cumsum_local"], 4) == 1.7226,
            "wrong cumulative local test BPB")
    require(round(reach2_upgrade_values["cumsum"], 4) == 1.7278,
            "wrong cumulative test BPB")

    require(reach2_route.get("status") == "TARGET_COMPLETE", "Reach2 route incomplete")
    require(reach2_route.get("adjudication") == "SUPPORTED", "Reach2 route not supported")
    require(reach2_route.get("base_parameters") == 729_088, "wrong routed base size")
    require(reach2_route.get("added_trainable_parameters") == 3_840,
            "wrong routed parameter count")
    require(reach2_route.get("total_parameters") == 732_928,
            "wrong Reach2 total parameters")
    require(all(reach2_route["seed_direction_passes"].values()),
            "not all Reach2 seeds passed")
    require(close(reach2_route["medians"]["exhaustive_test"]["local"]["all"]["bpb"],
                  1.728206134482976), "wrong routed local test BPB")
    require(close(reach2_route["medians"]["exhaustive_test"]["routed"]["all"]["bpb"],
                  1.6867743336314847), "wrong Reach2 test BPB")
    require(close(reach2_route["medians"]["exhaustive_test"]["routed"]["exact_repeat"]["token_top1"],
                  0.5410136372888256), "wrong Reach2 exact-repeat top-1")

    reverse_lookup_csv = HERE / "figure_data/fig7_constraint_reverse_lookup.csv"
    require(reverse_lookup_csv.is_file(), "missing reverse-lookup figure data")
    with reverse_lookup_csv.open(newline="", encoding="utf-8") as handle:
        reverse_lookup_rows = {row["operation"]: row for row in csv.DictReader(handle)}
    reverse_lookup_expected = {
        "Fixed-distance transport": {
            "local_test_bpb": reach2_upgrade_values["dyadic_local"],
            "historical_test_bpb": reach2_upgrade_values["dyadic"],
            "pass_count": reach2_dyadic["adjudication"]["seeds_passing_both_long_distance_directions"],
            "seed_count": 3,
            "added_parameters": reach2_dyadic["arms"][0]["trainable_parameters"],
            "targets_per_arm": reach2_dyadic["arms"][0]["target_tokens"],
            "status": reach2_dyadic["adjudication"]["status"],
        },
        "Complete-prefix mixing": {
            "local_test_bpb": reach2_upgrade_values["cumsum_local"],
            "historical_test_bpb": reach2_upgrade_values["cumsum"],
            "pass_count": reach2_cumsum["adjudication"]["seeds_passing_both_long_distance_directions"],
            "seed_count": 3,
            "added_parameters": reach2_cumsum["arms"][0]["trainable_parameters"],
            "targets_per_arm": reach2_cumsum["arms"][0]["target_tokens"],
            "status": reach2_cumsum["adjudication"]["status"],
        },
        "Constraint-addressed lookup": {
            "local_test_bpb": reach2_route["medians"]["exhaustive_test"]["local"]["all"]["bpb"],
            "historical_test_bpb": reach2_route["medians"]["exhaustive_test"]["routed"]["all"]["bpb"],
            "pass_count": sum(bool(value) for value in reach2_route["seed_direction_passes"].values()),
            "seed_count": len(reach2_route["seed_direction_passes"]),
            "added_parameters": reach2_route["added_trainable_parameters"],
            "targets_per_arm": reach2_route["arms"][0]["accepted_tokens"],
            "status": reach2_route["adjudication"],
        },
    }
    require(set(reverse_lookup_rows) == set(reverse_lookup_expected),
            "wrong reverse-lookup figure rows")
    for operation, expected_values in reverse_lookup_expected.items():
        row = reverse_lookup_rows[operation]
        require(close(float(row["local_test_bpb"]), float(expected_values["local_test_bpb"])),
                f"reverse-lookup local BPB mismatch: {operation}")
        require(close(float(row["historical_test_bpb"]),
                      float(expected_values["historical_test_bpb"])),
                f"reverse-lookup historical BPB mismatch: {operation}")
        require(close(float(row["delta_test_bpb"]),
                      float(expected_values["historical_test_bpb"])
                      - float(expected_values["local_test_bpb"])),
                f"reverse-lookup delta mismatch: {operation}")
        for field in ("pass_count", "seed_count", "added_parameters", "targets_per_arm"):
            require(int(row[field]) == int(expected_values[field]),
                    f"reverse-lookup {field} mismatch: {operation}")
        require(row["status"] == expected_values["status"],
                f"reverse-lookup status mismatch: {operation}")

    reverse_lookup_provenance_path = (
        HERE / "figure_data/fig7_constraint_reverse_lookup_provenance.json"
    )
    reverse_lookup_provenance = load(reverse_lookup_provenance_path)
    provenance_sources = reverse_lookup_provenance["sources"]
    for operation, source_key in {
        "Fixed-distance transport": "reach2_dyadic",
        "Complete-prefix mixing": "reach2_cumsum",
        "Constraint-addressed lookup": "reach2_route",
    }.items():
        require(provenance_sources[operation]["sha256"] == sha256(source_files[source_key]),
                f"reverse-lookup source hash mismatch: {operation}")

    composition = reach2_support["composition"]
    composition_root = reach2_paths["composition"].parent
    base_checkpoint = (composition_root / composition["base"]["checkpoint"]).resolve()
    require(sha256(base_checkpoint) == composition["base"]["checkpoint_sha256"],
            "Reach2 base checkpoint hash mismatch")
    for seed, relative in composition["plugin"]["validated_checkpoints"].items():
        checkpoint = (composition_root / relative).resolve()
        require(sha256(checkpoint) == composition["plugin"]["validated_checkpoint_sha256"][seed],
                f"Reach2 routed checkpoint hash mismatch: {seed}")

    counterfactual = results["instruction_counterfactual"]
    continuation = results["instruction_continuation"]
    compact = results["factorial_compact"]
    wide = results["factorial_wide"]
    pretrained = results["factorial_pretrained"]
    old_capability = results["factorial_old_capability"]
    require(counterfactual.get("status") == "PASS", "counterfactual summary did not pass")
    require(close(counterfactual["groups"]["redundant_coord0"]["median_paired_instruction_switch_success"],
                  0.013020833333333334), "wrong redundant switch result")
    require(close(counterfactual["groups"]["counterfactual_coord0"]["median_paired_instruction_switch_success"],
                  0.9947916666666666), "wrong counterfactual switch result")
    require(continuation.get("status") == "PASS", "instruction continuation did not pass")
    require(close(continuation["median_full_vocabulary_accuracy"], 0.98046875),
            "wrong continued held-out accuracy")
    require(all(close(value, 1.0) for value in continuation["instruction_switch_success_all_seeds"]),
            "instruction switching was not complete")
    require(compact["selected_best"]["generation_readout"]["joint_successes"] == 31,
            "wrong compact factorial readout")
    require(wide["selected_best"]["generation_readout"]["joint_successes"] == 64,
            "wrong wide factorial readout")
    require(pretrained["selected_best"]["generation_readout"]["joint_successes"] == 64,
            "wrong pretrained factorial readout")
    require(next(row for row in wide["trace"] if row["update"] == 4000)["generation_readout"]["joint_successes"] == 64,
            "wrong random first full readout")
    require(next(row for row in pretrained["trace"] if row["update"] == 2000)["generation_readout"]["joint_successes"] == 64,
            "wrong pretrained first full readout")
    require(close(old_capability["states"]["initial"]["validation_token_top1"], 0.4945716857910156),
            "wrong initial old-capability readout")
    require(close(old_capability["states"]["selected_update_2000"]["validation_token_top1"],
                  0.09521102905273438), "wrong selected old-capability readout")
    require(load(ROOT / "output/reach_tinystories_matched_width_v33/VALIDATION_REPORT.json").get("status") == "PASS",
            "matched-width validation did not pass")
    require(load(ROOT / "output/reach_tinystories_pretrained_relearn_v34/VALIDATION_REPORT.json").get("status") == "PASS",
            "pretrained relearning validation did not pass")

    finite_v40 = results["finite_objective_v40"]
    diagnostic_v40 = results["place_diagnostic_v40"]
    balanced_v41 = results["balanced_constraints_v41"]
    balanced_validation_v41 = results["balanced_validation_v41"]
    surface_v42 = results["surface_replay_v42"]
    surface_validation_v42 = results["surface_validation_v42"]
    require(diagnostic_v40.get("status") == "PASS", "v40 place diagnostic did not pass")
    require(balanced_validation_v41.get("status") == "PASS", "v41 validation did not pass")
    require(surface_validation_v42.get("status") == "PASS", "v42 replay validation did not pass")
    require(finite_v40["source_checkpoint_sha256"] == balanced_v41["source_checkpoint_sha256"],
            "v40 and v41 do not share the registered source state")
    v40_counts = {"character": 0, "place": 0, "word": 0, "joint": 0}
    prompt_pattern = re.compile(
        r"Character:\s*([^\r\n]+)\r?\nPlace:\s*([^\r\n]+)\r?\nRequired word:\s*([^\r\n]+)"
    )
    for row in finite_v40["generations"]:
        match = prompt_pattern.search(row["prompt"])
        require(match is not None, "could not parse v40 registered prompt")
        character, place, word = (value.strip() for value in match.groups())
        opening = re.split(r"[.!?]", row["continuation"], maxsplit=1)[0]
        hits = {
            "character": bool(re.search(rf"\b{re.escape(character)}\b", opening, re.IGNORECASE)),
            "place": bool(re.search(rf"\b{re.escape(place)}\b", opening, re.IGNORECASE)),
            "word": bool(re.search(rf"\b{re.escape(word)}\b", opening, re.IGNORECASE)),
        }
        for key in hits:
            v40_counts[key] += int(hits[key])
        v40_counts["joint"] += int(all(hits.values()))
    require(v40_counts == {"character": 12, "place": 13, "word": 22, "joint": 4},
            "v40 opening readout mismatch")
    require(close(diagnostic_v40["archived_reconciliation"]["opening_place_rate"], 13 / 32),
            "v40 diagnostic opening-place mismatch")
    require(diagnostic_v40["teacher_forced_opening_place"]["overall"]["span_top1_rows"] == 141,
            "v40 teacher-forced place span mismatch")
    require(balanced_v41["selected_update"] == 1250, "wrong v41 selected update")
    require(close(balanced_v41["selected_metrics"]["control_place_span_exact"], 1.0),
            "wrong v41 exact place span")
    require(close(balanced_v41["selected_metrics"]["control_character_span_exact"], 0.90625),
            "wrong v41 exact character span")
    require(close(balanced_v41["selected_metrics"]["control_word_span_exact"], 0.90625),
            "wrong v41 exact word span")
    require(balanced_v41["generation_summary"]["samples"] == 128,
            "wrong v41 generation sample count")
    require(close(balanced_v41["generation_summary"]["place_opening_rate"], 1.0),
            "wrong v41 opening place rate")
    require(close(balanced_v41["generation_summary"]["joint_opening_rate"], 124 / 128),
            "wrong v41 joint opening rate")
    require(surface_v42["decoder"] == {"temperature": 0.5, "top_p": 0.8, "seed": 41101, "tokens": 32},
            "wrong v42 matched decoder")
    require(surface_v42["overconstrained_full_story_v34"]["unique_surface_skeletons"] == 1,
            "wrong v34 surface-form count")
    require(close(surface_v42["overconstrained_full_story_v34"]["largest_skeleton_fraction"], 1.0),
            "wrong v34 dominant surface fraction")
    require(surface_v42["readout_scoped_v41"]["unique_surface_skeletons"] == 15,
            "wrong v41 surface-form count")
    require(close(surface_v42["readout_scoped_v41"]["largest_skeleton_fraction"], 0.3515625),
            "wrong v41 dominant surface fraction")
    require(close(surface_v42["readout_scoped_v41"]["surface_skeleton_entropy_bits"],
                  2.6440837743549976), "wrong v41 surface entropy")
    require(surface_validation_v42["old_full_32_token_window"]["joint"] == {"count": 64, "rate": 1.0},
            "wrong v34 matched-decoder semantic readout")

    decomposition = results["decomposition_factorial"]
    require(decomposition.get("status") == "TARGET_COMPLETE",
            "architecture-data factorial is incomplete")
    require(len(decomposition.get("arms", [])) == 12,
            "wrong architecture-data factorial arm count")
    require(
        sha256(ROOT / "experiments/reach2_architecture_data_factorial_v1/PROTOCOL_FREEZE.md")
        == decomposition["protocol_sha256"],
        "architecture-data factorial protocol hash mismatch",
    )
    require(
        sha256(ROOT / "experiments/reach2_architecture_data_factorial_v1/model.py")
        == decomposition["model_sha256"],
        "architecture-data factorial model hash mismatch",
    )
    require(
        sha256(ROOT / "experiments/reach2_architecture_data_factorial_v1/run.py")
        == decomposition["runner_sha256"],
        "architecture-data factorial runner hash mismatch",
    )
    factorial_groups = decomposition["aggregate"]["groups"]
    expected_factorial = {
        "reach2+conventional": (0, 0, 0),
        "reach2+functional": (3, 3, 3),
        "transformer+conventional": (0, 0, 0),
        "transformer+functional": (0, 3, 0),
    }
    for name, expected_counts in expected_factorial.items():
        group = factorial_groups[name]
        actual_counts = (
            group["new_capability_seeds"],
            group["old_resident_seeds"],
            group["conjunction_seeds"],
        )
        require(actual_counts == expected_counts,
                f"wrong architecture-data factorial counts: {name}")
    reach2_functional = factorial_groups["reach2+functional"]
    require(close(reach2_functional["median_4hop_counterfactual_exact"], 0.9921875),
            "wrong factorial four-hop readout")
    require(close(reach2_functional["median_8hop_counterfactual_exact"], 0.9765625),
            "wrong factorial eight-hop readout")
    require(close(reach2_functional["median_switch_success"], 0.984375),
            "wrong factorial switch readout")
    require(close(reach2_functional["median_invariance_success"], 0.9765625),
            "wrong factorial invariance readout")
    require(close(reach2_functional["median_old_retained_fraction"], 1.0),
            "wrong factorial old-function residence")
    require({arm["trainable_parameters"] for arm in decomposition["arms"]
             if arm["architecture"] == "reach2"} == {434_944},
            "wrong Reach2 factorial parameter count")
    require({arm["trainable_parameters"] for arm in decomposition["arms"]
             if arm["architecture"] == "transformer"} == {435_712},
            "wrong causal-control factorial parameter count")
    require(all(close(arm["source_old_function"]["top1"], 1.0)
                for arm in decomposition["arms"]),
            "a factorial arm does not start from exact old capability")

    figures = [
        "fig1_architecture_reachability.pdf",
        "fig2_density_rank_stability.pdf",
        "fig3_minimal_separator_and_cost.pdf",
        "fig4_scale_and_constraints.pdf",
        "fig5_100m_constraint_residence.pdf",
        "fig6_reach_evolution.pdf",
        "fig7_constraint_reverse_lookup.pdf",
        "fig8_data_determination.pdf",
        "fig9_goal_directed_training.pdf",
    ]
    for name in figures:
        require((HERE / "figures" / name).is_file(), f"missing figure: {name}")

    tex = "\n".join([
        (HERE / "main.tex").read_text(encoding="utf-8"),
        (HERE / "sections_three_stage.tex").read_text(encoding="utf-8"),
    ])
    anchors = [
        "10/10", "0/20", "2,197", "3.49 seconds", "0.0241 Wh",
        "3.3577", "3.8979", "3.9703", "five million",
        "310,795,068", "3.0613", "2.3625", "2.1381", "1.6868", "54.10\\%",
        "Reach1.5", "26.624 million", "Reach2", "348,160", "2.6249", "1.9609",
        "shannon1948", "I(Z;Y)\\le I(S;Y)", "Complete-prefix mixing",
        "99.48\\%", "98.05\\%", "16,384", "$31/64$", "$64/64$",
        "49.46\\%", "9.52\\%", "64.6\\%", "90.3\\%",
        "Functional constraint compilation", "$128/128$", "$124/128$",
        "15 opening forms", "2.644",
        "Architecture Supplies Reachable Functions", "Data Determine the Function",
        "Optimization Finds and Stabilizes the Function", "eq:functional-data",
        "full-factorial pool", "Mechanical repetition", "uninterrupted trajectory",
        "tab:factorial-decomposition", "99.22\\%", "97.66\\%", "98.44\\%",
    ]
    for anchor in anchors:
        require(anchor in tex, f"missing manuscript anchor: {anchor}")
    require((HERE / "main.pdf").is_file(), "main.pdf has not been compiled")

    functional_training = validate_functional_training()
    report = {
        "status": "PASS",
        "goal_directed_functional_training": functional_training,
        "exact_function_source_validation": "PASS",
        "exact_figure_source_tables_verified": len(table_hashes),
        "scale_rows_recomputed_from_json": len(expected),
        "stress_trace_rows_verified": len(stress_rows),
        "stress_replay_rows_verified": len(replay_rows),
        "reach15_continuation_validation": "PASS",
        "stress_checkpoint_safe_loads": len(stress_validation["checkpoint_safe_loads"]),
        "stress_validation_status": stress_validation["status"],
        "reach1_source_sha256_match": True,
        "reach1_baseline_match": True,
        "reach1_table_rows_verified": len(reach_rows),
        "reach1_validation_status": {name: load(path)["status"] for name, path in reach_validations.items()},
        "reach2_corpus_manifest": {
            "status": reach2_corpus["status"],
            "source_dataset": reach2_corpus["source_dataset"],
            "vocab_size": reach2_corpus["vocab_size"],
            "split_tokens": expected_split_tokens,
            "byte_roundtrip_verified": True,
        },
        "reach2_upgrade_values": reach2_upgrade_values,
        "reverse_lookup_figure_rows_verified": len(reverse_lookup_rows),
        "reverse_lookup_figure_data_sha256": sha256(reverse_lookup_csv),
        "reverse_lookup_provenance_sha256": sha256(reverse_lookup_provenance_path),
        "reach2_seed_direction_passes": reach2_route["seed_direction_passes"],
        "reach2_compact_interface": {
            "status": reach2_compact["adjudication"],
            "parameters": reach2_compact["parameters"],
            "matched_targets": reach2_compact["target_tokens"],
            "initial_bpb": reach2_compact["initial"]["bpb"],
            "selected_bpb": reach2_compact["selected"]["bpb"],
            "direct_matched_bpb": reach2_direct_2048m["bpb"],
        },
        "reach2_support_status": {
            name: data["status"] for name, data in reach2_support.items()
        },
        "reach2_support_sha256": {
            name: sha256(path) for name, path in reach2_paths.items()
        },
        "constraint_specificity": {
            "v40_opening_counts": v40_counts,
            "v41_joint_opening": balanced_v41["generation_summary"]["joint_opening_rate"],
            "v41_place_opening": balanced_v41["generation_summary"]["place_opening_rate"],
            "v34_surface_forms": surface_v42["overconstrained_full_story_v34"]["unique_surface_skeletons"],
            "v41_surface_forms": surface_v42["readout_scoped_v41"]["unique_surface_skeletons"],
            "v41_surface_entropy_bits": surface_v42["readout_scoped_v41"]["surface_skeleton_entropy_bits"],
            "v41_validation_status": balanced_validation_v41["status"],
            "v42_validation_status": surface_validation_v42["status"],
        },
        "architecture_data_factorial": {
            "status": decomposition["status"],
            "arms_verified": len(decomposition["arms"]),
            "groups": {
                name: {
                    "new_capability_seeds": value["new_capability_seeds"],
                    "old_resident_seeds": value["old_resident_seeds"],
                    "conjunction_seeds": value["conjunction_seeds"],
                }
                for name, value in factorial_groups.items()
            },
        },
        "figures_present": len(figures),
        "manuscript_anchors_checked": len(anchors),
        "source_json_sha256": {name: sha256(path) for name, path in source_files.items()},
        "stress_validation_sha256": sha256(stress_validation_path),
        "reach1_validation_sha256": {name: sha256(path) for name, path in reach_validations.items()},
        "reach1_table_sha256": sha256(HERE / "figure_data/tab_reach1_constraint_pool.csv"),
        "table_sha256": table_hashes,
    }
    (HERE / "VALIDATION_REPORT.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print("PASS: reach--constraint--search manuscript values match archived evidence")


if __name__ == "__main__":
    main()
