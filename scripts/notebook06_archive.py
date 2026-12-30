"""Verify frozen Notebook 06 evidence without reading any dataset or running a cell."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'reports/failure_prediction'
VERSION = BASE / 'consolidation/v2'
ARCHIVE = ROOT / 'archive/notebooks/failure_prediction'
MIGRATION = VERSION / 'migration_manifest.json'
MANIFEST_SHA256 = '120349473ae098527f33544079c13bae7a9434d4046b07430a0f94c33403b55d'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def migration():
    raw = MIGRATION.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError('Unexpected Notebook 06 migration record')
    return json.loads(raw)


def historical_path(name, expected):
    """Resolve only explicitly migrated keys. Never substitute a different digest."""
    entry = migration()['snapshots'].get(name)
    if entry is None or expected != entry["sha256"]:
        if __package__:
            from .notebook_history import AUDIT, evidence
        else:
            from notebook_history import AUDIT, evidence
        if entry is not None:
            versions = json.loads((AUDIT / "evidence.json").read_bytes())
            if expected not in versions.get(name, {}):
                raise ValueError("Historical identity mismatch: " + name)
        return evidence(name, expected)
    path = ROOT / entry['archive']
    if expected != entry['sha256'] or path.resolve() != path or not path.is_relative_to(ARCHIVE):
        raise ValueError('Historical identity mismatch: ' + name)
    return path


def verify():
    manifest = migration()
    counts = {}

    def check(group, records):
        for name, expected in records.items():
            if digest(historical_path(name, expected)) != expected:
                raise ValueError('Integrity failure: ' + name)
        counts[group] = len(records)

    check('archives', {k:v['sha256'] for k,v in manifest['snapshots'].items()})
    check('prior_records', manifest['prior_records'])
    for p in manifest['prior_records']:
        if not p.endswith('.json'):
            continue
        doc = json.loads((ROOT / p).read_bytes())
        if p.endswith('manifest.json'):
            check(p, doc.get('outputs_except_self', doc.get('sha256')))
        elif p.endswith(('input_hashes.json', 'before.json')):
            check(p, doc)
        elif p.endswith('integrity_verification.json'):
            check(p, doc['source_and_manifest_sha256'])
    return counts


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))

