"""Independently reconstruct development rows and audit saved ranking experiments."""

import json
import numpy as np
from threadpoolctl import threadpool_limits

from scripts.forecast_ranking import (
    freeze,
    prepare,
    sample,
    weights,
    PARAMS,
    SETS,
    ENV,
    digest,
    reload_pair,
    score,
    ranking,
    ROOT,
    NAMES,
    verify,
)
from scripts.ranking_runs import directory, storage
from scripts.ranking_figures import OUT, read


def audit():
    lock = freeze()
    sides = prepare()
    hashes = {}
    for alg in NAMES:
        table = read(alg)
        assert len(table.groupby(["fold", "hours", "configuration", "weight"])) == 32
        for item in table.itertuples():
            path = directory(alg) / (item.id + ".json")
            r = json.loads(path.read_bytes())
            assert r["environment"] == ENV and r["protocol"] == lock and r["parity"]
            names = SETS[item.configuration]
            assert r["features"] == names
            x, y, train, _ = sample(sides, item.fold, "train", item.hours, item.configuration)
            v, t, dates, _ = sample(sides, item.fold, "evaluation", item.hours, item.configuration)
            assert train.max() + np.timedelta64(item.hours, "h") < dates.min()
            cw, ratio = weights(y)
            params = PARAMS[alg].copy()
            if alg == "XGB":
                params.update(scale_pos_weight=ratio if item.weight == "B" else 1.0)
            else:
                params.update(class_weight=cw if item.weight == "B" else None)
            assert json.loads(json.dumps(params)) == r["parameters"]
            folder = storage(alg, item.id) / r["attempt"]
            assert all(digest(folder / f) == val for f, val in r["hashes"].items())
            m, z = reload_pair(alg, folder)
            if alg == "LR":
                np.testing.assert_allclose(z.mean_, x.mean(), atol=1e-12)
                np.testing.assert_allclose(z.var_, x.var(ddof=0), atol=1e-12)
                assert z.n_samples_seen_ == len(y)
            with threadpool_limits(1, user_api="blas"):
                s = score(alg, m, z, v, names)
            with np.load(folder / "evaluation.npz") as data:
                np.testing.assert_array_equal(dates, data["time"])
                np.testing.assert_array_equal(t, data["y"])
                np.testing.assert_allclose(s, data["s"], rtol=1e-12, atol=1e-12)
            for metric, value in ranking(t, s).items():
                np.testing.assert_allclose(value, getattr(item, metric), rtol=1e-12, atol=1e-12)
            del m, z
        print(alg, "32 verified", flush=True)
        for path in directory(alg).iterdir():
            hashes[path.relative_to(ROOT).as_posix()] = digest(path)
    for filename in [
        "forecast_ranking",
        "ranking_runs",
        "forecast_features",
        "forecast_folds",
        "ranking_figures",
        "ranking_review",
        "check_ranking",
        "verify_targets",
    ]:
        p = ROOT / "scripts" / (filename + ".py")
        hashes[p.relative_to(ROOT).as_posix()] = digest(p)
    duplicate = storage("RF", "RF-U-F1-1h-A")
    copies = {}
    if (duplicate / "attempt2").is_dir():
        for p in (duplicate / "attempt1").iterdir():
            copies[p.name] = digest(p) == digest(duplicate / "attempt2" / p.name)
    record = dict(
        protocol=lock,
        verified=96,
        historical=verify(),
        sha256=hashes,
        first_forest_attempt_byte_parity=copies,
    )
    (OUT / "audit.json").write_text(json.dumps(record, indent=2))


if __name__ == "__main__":
    audit()
