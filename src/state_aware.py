"""State-conditioned statistical detector. Inference never needs labels."""
import numpy as np
import pandas as pd

ANALOG = ["TP2", "H1", "DV_pressure", "Reservoirs", "Oil_temperature", "Motor_current"]
DIGITAL = ["COMP", "DV_eletric", "Towers", "MPG", "LPS", "Pressure_switch"]
STATES = np.array([format(i, "06b") for i in range(64)])


def encode(frame):
    """Validate before casting. Missing or invalid bits yield a missing category."""
    bits = frame[DIGITAL]
    valid = bits.isin([0, 1]).all(axis=1)
    codes = np.full(len(frame), -1, dtype=np.int16)
    codes[valid] = bits.loc[valid].to_numpy(dtype=np.int16) @ (1 << np.arange(5, -1, -1))
    return pd.Series(pd.Categorical.from_codes(codes, STATES), index=frame.index,
                     name="operating_state")


def normal(frame):
    """Offline reference mask, never used at inference."""
    return (frame.failure_label.eq(0) & frame.failure_within_24h.eq(0)
            & finite_rows(frame))


def fit(frame, minimum, tolerance):
    """One float64 training pass per observed state; empty states stay invalid."""
    state = encode(frame)
    ok = normal(frame) & state.notna()
    groups = frame.loc[ok, ANALOG].astype("float64").groupby(state[ok], observed=True)
    counts = groups.size().reindex(STATES, fill_value=0)
    mean = groups.mean().reindex(STATES)
    var = groups.var(ddof=0).reindex(STATES)
    table = pd.MultiIndex.from_product([STATES, ANALOG], names=["state","sensor"]).to_frame(index=False)
    table["count"] = table.state.map(counts)
    table["supported"] = table["count"].ge(minimum)
    table["mean"] = mean.to_numpy().ravel()
    table["variance"] = var.to_numpy().ravel()
    table["std"] = np.sqrt(table.variance)
    table["near_zero"] = table["std"].le(tolerance)
    table["valid"] = (table.supported & np.isfinite(table["mean"])
                      & np.isfinite(table["std"]) & table["std"].gt(tolerance))
    return table


def read_global(path):
    """Require ordered finite means and strictly positive global scales."""
    g = pd.read_csv(path, index_col="Sensor", float_precision="round_trip")
    if (list(g.index) != ANALOG or not np.isfinite(g[["Mean","Std"]]).all().all()
            or not g.Std.gt(0).all()):
        raise ValueError("Invalid global fallback parameters or sensor order")
    return g


def lookup(table, global_params, tolerance):
    """Compile immutable rows 0..63 plus an invalid digital row at index 64."""
    if list(zip(table.state, table.sensor)) != [(s,j) for s in STATES for j in ANALOG]:
        raise ValueError("State/sensor ordering mismatch")
    if list(global_params.index) != ANALOG:
        raise ValueError("Invalid global sensor order")
    mu, sigma = global_params[["Mean","Std"]].to_numpy(dtype=float).T
    if not (np.isfinite(mu).all() and np.isfinite(sigma).all() and (sigma > 0).all()):
        raise ValueError("Invalid global parameters")
    usable = (table.supported & table.valid & np.isfinite(table["mean"])
              & np.isfinite(table["std"]) & table["std"].gt(tolerance))
    def matrix(col, default):
        rows = np.where(usable.to_numpy().reshape(64,6), table[col].to_numpy().reshape(64,6), default)
        return np.vstack([rows, np.broadcast_to(default,(1,6))])
    result = dict(mean=matrix("mean",mu), std=matrix("std",sigma),
                  fallback=np.r_[(~usable).to_numpy().reshape(64,6).sum(axis=1),6],
                  count=np.r_[table["count"].to_numpy()[::6],0],
                  supported=np.r_[table.supported.to_numpy()[::6],False])
    for values in result.values():
        values.setflags(write=False)
    return result


def score(frame, model):
    """Score independently by row. The caller supplies only timestamps, segments and sensors."""
    state = encode(frame)
    codes = state.cat.codes.to_numpy().astype(int)
    codes[codes < 0] = 64
    good = finite_rows(frame)
    x = frame[ANALOG].to_numpy(dtype=float, na_value=np.nan)
    z = (x - model["mean"][codes]) / model["std"][codes]
    z[~good] = np.nan
    if not np.isfinite(z[good]).all():
        raise FloatingPointError("Nonfinite standardized readings")
    winner = np.abs(z).argmax(axis=1)
    signed = z[np.arange(len(z)), winner]
    n = model["fallback"][codes]
    supported = model["supported"][codes]
    counts = model["count"][codes]
    reason = np.select([~good, codes == 64, counts == 0, ~supported, n > 0],
                       ["invalid_analog","invalid_digital","unseen_reference","rare","invalid_scale"],
                       default="none")
    out = frame[["timestamp","segment_id"]].copy()
    out["operating_state"] = state
    out["state_is_supported"] = supported
    out["state_reference_count"] = counts
    out["anomaly_score"] = np.abs(signed)
    out["dominant_sensor"] = pd.Categorical.from_codes(np.where(good,winner,-1), ANALOG)
    out["signed_dominant_z"] = signed
    out["fallback_used"] = good & (n > 0)
    out["fallback_sensor_count"] = np.where(good,n,0)
    out["fallback_reason"] = pd.Categorical(reason)
    out["scoring_status"] = pd.Categorical(np.where(good,"scored","unscorable"))
    return out, pd.DataFrame(z, index=frame.index, columns=ANALOG)


def restore(folder):
    """Read portable CSVs with six-character keys and no precision loss."""
    import json
    cfg = json.loads((folder / "state_aware_configuration.json").read_text())
    if cfg["analog"] != ANALOG or cfg["digital"] != DIGITAL:
        raise ValueError("Unexpected sensor contract")
    table = pd.read_csv(folder / "state_parameters.csv", dtype={"state":str},
                        float_precision="round_trip", keep_default_na=False, na_values=["NA"])
    if not table.supported.equals(table["count"].ge(cfg["min_count"])):
        raise ValueError("Inconsistent support flags")
    return lookup(table, read_global(folder / "global_fallback.csv"), cfg["tolerance"]), cfg


def finite_rows(frame):
    return np.isfinite(frame[ANALOG].to_numpy(dtype=float, na_value=np.nan)).all(axis=1)
