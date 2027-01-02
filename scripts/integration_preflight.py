import hashlib, json, subprocess, pathlib

P = pathlib.Path


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    return {
        p.as_posix(): digest(p)
        for d in ["reports", "configs", "audit", "archive", "models", "notebooks"]
        for p in P(d).rglob("*")
        if p.is_file()
        and "integrated_inference" not in str(p)
        and ("manifest" in p.name.lower() or p.suffix == ".ipynb" or d == "configs")
    }


if __name__ == "__main__":
    out = P("reports/integrated_inference/v1/preflight.json")
    data = dict(
        head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        status=subprocess.check_output(["git", "status", "--short"], text=True),
        historical=snapshot(),
    )
    if not out.exists():
        out.write_text(json.dumps(data, indent=2))
    else:
        assert data["historical"] == json.loads(out.read_text())["historical"]
    from src import explainability as e, anomaly_registry as a

    a.specification()
    for k, r in e.registry().items():
        if "configuration" in r:
            e.frozen.checked(e.ROOT / r["configuration"], r["configuration_sha256"])
        else:
            e.frozen.runtime(r["runtime"])
            e.frozen.checked(
                e.ROOT / r["threshold_registry"], r["threshold_registry_sha256"]
            )
    print(len(data["historical"]), k)
