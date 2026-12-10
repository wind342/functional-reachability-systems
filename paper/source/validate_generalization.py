"""Recount new-question manuscript anchors from original generated strings."""
import collections
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / 'output/cfq_v5_generalization_probe_v1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rows(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def canonical(text):
    head, body = text.split(' { ', 1)
    assert body.endswith(' }')
    return head + ' { ' + ' . '.join(sorted(set(body[:-2].split(' . ')))) + ' }'


def validate():
    config = read(RUN / 'CONFIG.json')
    summary = read(RUN / 'SUMMARY.json')
    assert summary['selected_step'] == 1500 and summary['parameters'] == 2043832
    assert config['training_updates'] == 0 and config['probe_sampling_seed'] == 1211
    assert sha(ROOT / config['checkpoint']) == config['checkpoint_sha256']
    for name, digest in read(RUN / 'MANIFEST.json').items():
        assert sha(RUN / name) == digest, name
    for name, digest in config['source_sha256'].items():
        path = RUN / 'RUN_SOURCE_EXECUTED.py' if name.endswith('run_probe.py') else ROOT / name
        assert sha(path) == digest, name
    seen_q, seen_p = set(), set()
    for rel in ('mcd1_goal_constraints_v4_final/train_augmented.jsonl',
                'mcd1_functional_controls_v5/constraints.jsonl'):
        with (ROOT / 'data_private/cfq_official/processed' / rel).open(encoding='utf-8') as f:
            for line in f:
                row = json.loads(line)
                seen_q.add(row['questionPatternModEntities'])
                seen_p.add(canonical(row['sparqlPatternModEntities']))
    questions = {r['index']: r for r in rows(RUN / 'QUESTIONS.jsonl')}
    outputs = rows(RUN / 'PREDICTIONS.jsonl.gz')
    assert len(questions) == len(outputs) == len({r['index'] for r in outputs}) == 1473
    counts = collections.defaultdict(collections.Counter)
    action_pairs = collections.defaultdict(list)
    entity_only = 0
    for row in outputs:
        q = questions[row['index']]
        assert row['question'] == q['questionPatternModEntities']
        assert row['target'] == q['sparqlPatternModEntities']
        correct = row['prediction'] == row['target']
        family = q['family']
        c = counts[family]
        c['rows'] += 1; c['correct'] += correct
        if family == 'provided_anchor':
            assert row['question'] in seen_q
        else:
            assert row['question'] not in seen_q
        if canonical(row['target']) not in seen_p:
            c['new_program_rows'] += 1; c['new_program_correct'] += correct
        if family == 'action_composition':
            action_pairs[q['pair']].append(correct)
        if family == 'entity_binding' and not correct:
            entity_only += re.sub(r'\bM\d\b', 'ENTITY', row['prediction']) == re.sub(r'\bM\d\b', 'ENTITY', row['target'])
    expected = {'provided_anchor': (705, 705), 'attribute_order': (256, 256),
                'action_composition': (252, 256), 'entity_binding': (42, 256)}
    for family, (correct, total) in expected.items():
        assert counts[family]['correct'] == correct and counts[family]['rows'] == total
    assert counts['action_composition']['new_program_rows'] == 248
    assert counts['action_composition']['new_program_correct'] == 244
    assert len(action_pairs) == 128 and all(len(g) == 2 for g in action_pairs.values())
    assert sum(all(g) for g in action_pairs.values()) == 125
    assert entity_only == 212
    tex = (HERE / 'main.tex').read_text(encoding='utf-8') + (HERE / 'sections_three_stage.tex').read_text(encoding='utf-8')
    for anchor in ('256/256', '252/256', '42/256', '244 of those', '125 of 128', '212 of 214',
                   '0/167', '705', '768', '1211', 'Generalization of the realized function'):
        assert anchor in tex, anchor
    with (HERE / 'figure_data/tab_cfq_generalization.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['readout', 'correct', 'total'])
        writer.writeheader()
        writer.writerows({'readout': family, 'correct': c['correct'], 'total': c['rows']} for family, c in counts.items())
    result = {'status': 'PASS', 'counts': {k: dict(v) for k, v in counts.items()},
              'new_question_overlap': 0, 'source_checkpoint_unchanged': True,
              'both_orders_correct': 125, 'entity_only_errors': entity_only,
              'source_sha256': {str(p.relative_to(ROOT)): sha(p) for p in
                                (RUN / 'QUESTIONS.jsonl', RUN / 'PREDICTIONS.jsonl.gz', RUN / 'CONFIG.json', RUN / 'SUMMARY.json')}}
    (HERE / 'GENERALIZATION_VALIDATION.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    validate()
    print('PASS: original generated strings, new-question exclusion, checkpoint identity and manuscript counts')
