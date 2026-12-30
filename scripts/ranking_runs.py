"""Sequential checkpoints for the canonical notebook."""

import traceback
import json
import gc
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from scripts.forecast_ranking import (
    NAMES,
    MODELS,
    BASE,
    ENV,
    SETS,
    HOURS,
    sample,
    fit_one,
    ranking,
    digest,
)


def directory(alg):
    return BASE / NAMES[alg] / "v1"


def storage(alg, key):
    return MODELS / NAMES[alg] / "v1" / key


def run(alg, sides, lock):
    previous = {"RF": "LR", "XGB": "RF"}.get(alg)
    if previous:
        prior = pd.read_csv(directory(previous) / "results.csv")
        if (
            len(prior) != 32
            or prior.id.nunique() != 32
            or not prior.parity.all()
            or not prior.protocol.eq(lock).all()
            or not prior.status.eq("complete").all()
        ):
            raise RuntimeError("Previous step is incomplete or belongs to another protocol")
    out = directory(alg)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in (1, 2):
        for h in HOURS:
            for k, names in SETS.items():
                x, y, train, r = sample(sides, i, "train", h, k)
                v, t, dates, q = sample(sides, i, "evaluation", h, k)
                assert train.max() + np.timedelta64(h, "h") < dates.min()
                for w in "UB":
                    key = f"{alg}-{w}-F{i}-{h}h-{k}"
                    meta = out / (key + ".json")
                    folder = storage(alg, key)
                    row = dict(
                        id=key,
                        algorithm=alg,
                        weight=w,
                        fold=i,
                        hours=h,
                        configuration=k,
                        features=names,
                        environment=ENV,
                        protocol=lock,
                        train_n=len(y),
                        eval_n=len(t),
                        train_pos=int(y.sum()),
                        train_neg=int(len(y) - y.sum()),
                        eval_pos=int(t.sum()),
                        eval_neg=int(len(t) - t.sum()),
                        train_events=r.events,
                        eval_events=q.events,
                        available_pct=float(q.availability_pct),
                        window_pct=float(q.window_pct),
                    )
                    if not meta.exists():
                        folder.mkdir(parents=True, exist_ok=True)
                        path = folder / ("attempt" + str(len(list(folder.iterdir())) + 1))
                        path.mkdir()
                        row.update(attempt=path.name)
                        try:
                            with threadpool_limits(1, user_api="blas"):
                                s = fit_one(alg, w, x, y, v, path, row)
                            np.savez(path / "evaluation.npz", time=dates, y=t, s=s)
                            row.update(
                                ranking(t, s),
                                throughput=len(t) / row["score_s"],
                                status="complete" if row.get("converged", True) else "nonconverged",
                            )
                        except Exception:
                            row.update(status="failed", error=traceback.format_exc())
                            print(row["error"], flush=True)
                        row.update(hashes={f.name: digest(f) for f in path.iterdir()})
                        tmp = meta.with_suffix(".tmp")
                        tmp.write_text(json.dumps(row, indent=2))
                        tmp.rename(meta)
                    saved = json.loads(meta.read_bytes())
                    assert saved["protocol"] == lock and saved["id"] == key
                    path = folder / saved["attempt"]
                    assert all(digest(path / f) == d for f, d in saved["hashes"].items())
                    if saved["status"] == "complete":
                        assert saved["parity"] and saved["features"] == names
                        with np.load(path / "evaluation.npz") as data:
                            assert np.array_equal(data["time"], dates) and np.array_equal(
                                data["y"], t
                            )
                            assert all(saved[p] == a for p, a in ranking(t, data["s"]).items())
                    rows.append({p: a for p, a in saved.items() if not isinstance(a, (list, dict))})
                    gc.collect()
    df = pd.DataFrame(rows)
    assert len(df) == df.id.nunique() == 32
    if not (out / "results.csv").exists():
        df.to_csv(out / "results.csv", index=False)
    else:
        pd.testing.assert_frame_equal(pd.read_csv(out / "results.csv"), df, check_dtype=False)
    if not df.status.eq("complete").all():
        raise RuntimeError("Review incomplete step before advancing")
    return df
