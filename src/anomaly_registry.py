"""Strict local registry anchored in the owner-approved protocol."""
from pathlib import Path
import hashlib
import importlib.metadata as metadata
import io
import json
import logging
import platform
import time

import joblib
import numpy as np
from . import isolation_forest as forest, pca_detector as pca, state_aware

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'configs/anomaly_inference_registry.json'
PROTOCOL = 'reports/model_comparison/heldout_test_protocol.json'
DIGEST = '3d393f73ebd0c0bda7cbe3b601ab5c255514aba2f597036f9fe20698c5528c95'
IDS = ('Global','IF-C','PCA-C')
LOG = logging.getLogger('machsense.anomaly')

class IntegrityError(ValueError):
    """Fatal local installation or frozen contract error."""

def require(condition, reason):
    if not condition:
        raise IntegrityError(reason)

def canonical(doc):
    return (json.dumps(doc, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def verified(relative, digest, suffix):
    p = ROOT / relative
    require(not Path(relative).is_absolute() and '..' not in Path(relative).parts and
            p.resolve() == p and p.suffix == suffix, 'Untrusted artifact location or format')
    try:
        raw = p.read_bytes()
    except OSError as exc:
        raise IntegrityError('Missing or unreadable artifact') from exc
    require(hashlib.sha256(raw).hexdigest() == digest, 'Artifact checksum mismatch')
    return raw

def specification():
    contract = json.loads(verified(PROTOCOL,DIGEST,'.json'))
    rows = []
    for r in contract['models']:
        m = r['model']
        path, digest = next(iter(r['artifacts'].items()))
        rows.append(dict(**r, model_version='sha256:'+digest, role=contract['roles'][m],
            algorithm=r['family'], artifact=path, sha256=digest, dtype='float32' if m=='IF-C' else 'float64',
            score={'Global':'max |Z|','IF-C':'-score_samples','PCA-C':'standardized SPE/30'}[m],
            capability={'Global':'dominant signed Z','IF-C':'unavailable','PCA-C':'residual contributions and T2'}[m],
            evaluation='reports/heldout_evaluation/'+m, production_ready=False))
    return dict(schema_version=1,package_version='1.0.0',protocol_sha256=DIGEST,models=rows,
                winner=None,production_ready=False,research_inference_available=True,
                budget_threshold_use='diagnostic research only')

def validate(doc):
    require(canonical(doc)==canonical(specification()),'Registry differs from approved schema or frozen values')
    for r in doc['models']:
        require(forest.schema_id(r['features'])==r['schema_sha256'],'Feature digest mismatch')
    return doc

def registry():
    try:
        raw = REGISTRY.read_bytes()
        obj = json.loads(raw)
        require(raw.replace(b'\r\n',b'\n')==canonical(obj),'Noncanonical or duplicate registry keys')
        return validate(obj)
    except (OSError,ValueError) as exc:
        raise IntegrityError('Invalid registry') from exc

def runtime(required):
    for name, value in required.items():
        actual = platform.python_version() if name=='python' else metadata.version(name)
        require(actual==value, f'Incompatible {name}, expected {value}')

def load(model_id):
    """Verify bytes before parsing the same in-memory snapshot. No path parameter or cache."""
    start = time.perf_counter()
    try:
        require(model_id in IDS,'Unknown detector')
        r = registry()['models'][IDS.index(model_id)]
        runtime(r['runtime'])
        cfg = json.loads(verified(r['configuration'],r['configuration_sha256'],'.json'))
        data = verified(r['artifact'],r['sha256'],'.csv' if model_id=='Global' else '.joblib')
        if model_id=='Global':
            model = state_aware.read_global(io.BytesIO(data))
            require(list(model.index)==r['features'],'Sensor order')
        else:
            require(cfg['artifact_sha256']==r['sha256'],'Configuration mismatch')
            model = joblib.load(io.BytesIO(data))
            if model_id=='IF-C':
                forest.validate_config(model,cfg)
            else:
                pca.validate_config(model,cfg)
                transform, scaler = model['pca'], model['scaler']
                a = transform.components_
                require(model['k']==11 and np.all(scaler.scale_>0) and
                    all(np.isfinite(x).all() for x in [a,transform.mean_,transform.explained_variance_,
                        scaler.mean_,scaler.scale_]) and np.max(abs(a@a.T-np.eye(30)))<1e-12,'PCA structure')
        LOG.info('loaded',extra=dict(operation='load',model_id=model_id,model_version=r['model_version'],
            registry_version=1,duration_s=time.perf_counter()-start))
        return r, model
    except Exception as exc:
        LOG.error('load rejected',extra=dict(operation='load',category=type(exc).__name__,registry_version=1))
        raise
