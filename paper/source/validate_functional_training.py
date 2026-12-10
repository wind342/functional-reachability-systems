"""Recompute the new manuscript tables from strings, groups and exposure records.

Read-only access to experimental sources. No model execution or training.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / "output/cfq_functional_controls_v5/seed101"
DATA = ROOT / "data_private/cfq_official/processed/mcd1_functional_controls_v5"
OLD = ROOT / "output/cfq_reach_goal_constraints_v4/diagnosis_v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def validate():
    summary = read(RUN / "SUMMARY.json")
    config = read(RUN / "CONFIG.json")
    manifest = read(DATA / "MANIFEST.json")
    groups = read(DATA / "GROUPS.json")
    panel = read(DATA / "PURPOSE_PANEL.json")
    exposure = read(RUN / "EXPOSURE.json")
    source = rows(DATA / "constraints.jsonl")
    outputs = rows(RUN / "FUNCTIONAL_OUTPUTS.jsonl.gz")
    check(len(source) == len(outputs) == 7316, "wrong constructed domain")
    check(len({x['index'] for x in outputs}) == 7316, "duplicate output identity")
    check(len(panel['ids']) == len(set(panel['ids'])) == 920, "wrong acceptance panel")
    by_id = {x['index']: x for x in outputs}
    for x in outputs:
        s = source[x['index']]
        check(x['question'] == s['questionPatternModEntities'], "question mismatch")
        check(x['target'] == s['sparqlPatternModEntities'], "target mismatch")
        check(x['presentations_before_selected_checkpoint'] == exposure['counts'][str(x['index'])] > 0,
              "missing or inconsistent actual exposure")
    for name, digest in manifest['files_sha256'].items():
        check(sha(DATA / name) == digest, f"modified data source: {name}")
    check(sha(ROOT / config['source']) == config['source_sha256'], "source checkpoint changed")
    check(sha(DATA / 'MANIFEST.json') == config['manifest_sha256'], "manifest mismatch")
    exp = ROOT / 'experiments/cfq_functional_controls_v5'
    check(sha(exp / 'train_controls.py') == config['code_sha256'], "training code mismatch")
    check(sha(exp / 'PROTOCOL.md') == config['protocol_sha256'], "protocol mismatch")
    check(config['parameters'] == 8*(576*288+288**2)+184*288+184 == 2043832, "parameters")
    check(config['vocabulary'] == 184 and config['seed'] == 101, "configuration")
    check(config['learning_rate'] == .001 and config['weight_decay'] == .01, "optimizer")
    check(config['gradient_clip'] == 1. and config['optimizer_restored'], "continuation")
    check(summary['selected_step'] == 1500 and summary['terminal_step'] == 6000, "steps")

    sources = {
        'before_panel': RUN / 'before_panel_predictions.jsonl.gz',
        'step500_panel': RUN / 'panel_step00500_predictions.jsonl.gz',
        'selected_panel': RUN / 'panel_step01500_predictions.jsonl.gz',
        'terminal_panel': RUN / 'panel_step06000_predictions.jsonl.gz',
        'complete_domain': RUN / 'FUNCTIONAL_OUTPUTS.jsonl.gz',
        'old_before': OLD / 'provided_control_predictions.jsonl.gz',
        'old_after': RUN / 'old_provided_selected_predictions.jsonl.gz',
    }
    expected = {'before_panel': (299,920), 'step500_panel': (913,920),
                'selected_panel': (920,920), 'terminal_panel': (919,920),
                'complete_domain': (7316,7316), 'old_before': (561,1659),
                'old_after': (336,1659)}
    counts = {}
    datasets = {}
    for name, path in sources.items():
        rr = rows(path)
        datasets[name] = rr
        correct = sum(x['prediction'] == x['target'] for x in rr)
        check((correct, len(rr)) == expected[name], f"wrong exact count: {name}")
        counts[name] = {'correct': correct, 'total': len(rr)}
        if name.endswith('panel'):
            check({x['index'] for x in rr} == set(panel['ids']), f"panel identities: {name}")
    olda = {x['index']: x for x in datasets['old_before']}
    oldb = {x['index']: x for x in datasets['old_after']}
    check(olda.keys() == oldb.keys(), "old panel identity changed")
    transitions = {'retained_correct': 0, 'lost_correct': 0, 'newly_correct': 0, 'both_wrong': 0}
    for i, a in olda.items():
        b = oldb[i]
        check(a['question'] == b['question'] and a['target'] == b['target'], "old panel target changed")
        first = a['prediction'] == a['target']
        last = b['prediction'] == b['target']
        key = 'retained_correct' if first and last else 'lost_correct' if first else 'newly_correct' if last else 'both_wrong'
        transitions[key] += 1
    check(list(transitions.values()) == [237,324,99,999], "old transitions")

    group_counts = {'attributes': (144,48), 'scope': (48,48), 'named': (3,48),
                    'atomic': (4,47), 'direction': (2,48)}
    group_readouts = {}
    for name, (number,size) in group_counts.items():
        gg = groups[name]
        check(len(gg) == number and all(len(g) == size for g in gg), f"group dimensions: {name}")
        complete = sum(all(by_id[i]['prediction'] == by_id[i]['target'] for i in g) for g in gg)
        check(complete == number, f"incomplete strict group: {name}")
        group_readouts[name] = {'groups': number, 'rows_per_group': size, 'complete': complete}
    history = rows(RUN / 'HISTORY.jsonl')
    first_complete = next(x for x in history if x['complete'] == 1.)
    check(first_complete['step'] == 1500 and round(first_complete['elapsed_seconds'],1) == 75., "first full time")
    check(round(summary['wall_seconds_training_and_periodic_acceptance'],1) == 294.5, "loop time")
    check(round(summary['training_seconds_excluding_periodic_acceptance'],1) == 284.9, "training time")
    check(round(summary['peak_allocated_mib'],1) == 1521.5, "GPU memory")
    tex = (HERE/'main.tex').read_text(encoding='utf-8') + (HERE/'sections_three_stage.tex').read_text(encoding='utf-8')
    for anchor in ['Goal-Directed Functional Constraint Training', '7,316/7,316',
                   '299/920', '920/920', '919/920', '2,043,832', '75.0 seconds',
                   '561/1,659', '336/1,659', 'Constraint construction at scale', 'app:cfq']:
        check(anchor in tex, f"missing manuscript anchor: {anchor}")
    for entry in read(HERE / 'PREDECESSOR_SHA256.json'):
        check(sha(ROOT/entry['path']) == entry['sha256'], "predecessor modified")
    with (HERE/'figure_data/tab_cfq_functional_acceptance.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['readout','correct','total'])
        writer.writeheader()
        writer.writerows({'readout': name, **v} for name,v in counts.items())
    report = {'status': 'PASS', 'strict_string_counts': counts,
              'complete_groups': group_readouts, 'old_panel_transitions': transitions,
              'actual_exposure_verified': 7316, 'predecessor_unchanged': True,
              'selected_update': 1500, 'first_complete_seconds': first_complete['elapsed_seconds'],
              'source_sha256': {str(p.relative_to(ROOT)): sha(p) for p in
                               list(sources.values()) + [RUN/'SUMMARY.json', RUN/'CONFIG.json',
                               DATA/'MANIFEST.json', DATA/'GROUPS.json', RUN/'EXPOSURE.json',
                               exp/'train_controls.py', exp/'PROTOCOL.md', exp/'build_data.py']}}
    (HERE/'FUNCTIONAL_TRAINING_VALIDATION.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    result = validate()
    print('PASS: CFQ counts, groups, exposure, configuration, times and original-file hashes')
