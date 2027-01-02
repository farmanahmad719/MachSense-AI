"""Start a temporary loopback server and measure real HTTP calls."""

import json, platform, socket, threading, time, sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from time import perf_counter as now
from scripts.backend_tests import guard, OUT

sys.addaudithook(guard)
import httpx, numpy as np, psutil, uvicorn
from api.main import create_app, Settings
from src.integrated_inference import scenarios


def save(name, value):
    (OUT / (name + ".json")).write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n"
    )


def main():
    config = Settings(
        enabled=["Global", "LR-B-F1-1h-B"],
        log_level="ERROR",
        environment="test",
        origins=[],
    )
    proc = psutil.Process()
    start = now()
    app = create_app(config)
    server = uvicorn.Server(
        uvicorn.Config(app, access_log=False, log_level="error", workers=1)
    )
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        thread.start()
        try:
            while not server.started:
                if not thread.is_alive() or now() - start > 180:
                    raise RuntimeError("Startup failed")
                time.sleep(0.01)
            init = now() - start
            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=60
            ) as client:
                smoke = {}
                for path in [
                    "/health",
                    "/ready",
                    "/docs",
                    "/openapi.json",
                    "/api/v1/models",
                    "/api/v1/models/Global",
                ]:
                    response = client.get(path).raise_for_status()
                    smoke[path] = response.status_code
                    if path == "/docs":
                        assert "SwaggerUIBundle" in response.text
                    if path == "/openapi.json":
                        save("openapi", response.json())
                url = "/api/v1/inference"
                fixture = [dict(r, TP2=20.0) for r in list(scenarios())[:16:2]]
                start_call = now()
                single = client.post(url, json=fixture[0]).raise_for_status().json()
                first_ms = (now() - start_call) * 1000
                output = (
                    client.post(url + "/batch?explain=true", json=fixture[1:])
                    .raise_for_status()
                    .json()
                )
                assert output[2]["anomaly"]["Global"]["alert"]["active"]
                assert all(
                    v["explanation"]["explanation_available"]
                    for v in [
                        *output[-1]["anomaly"].values(),
                        *output[-1]["ranking"].values(),
                    ]
                )
                save(
                    "examples",
                    dict(
                        single=fixture[0],
                        single_response=single,
                        batch=fixture[1:],
                        batch_response=output,
                    ),
                )
                save(
                    "smoke",
                    dict(
                        get=smoke,
                        single=200,
                        batch=200,
                        activation=output[2]["anomaly"]["Global"]["alert"],
                        explained=list(output[-1]["anomaly"])
                        + list(output[-1]["ranking"]),
                    ),
                )
                measurements = []

                def call(payload, explain):
                    path = url + ("/batch" if isinstance(payload, list) else "")
                    t = now()
                    res = client.post(
                        path, params={"explain": explain}, json=payload
                    ).raise_for_status()
                    ms = (now() - t) * 1000
                    for o in res.json() if isinstance(payload, list) else [res.json()]:
                        for d in (o["anomaly"] | o["ranking"]).values():
                            assert (
                                d["available"]
                                and d["explanation"]["explanation_available"] == explain
                            )
                    return ms

                import datetime as dt

                def row(asset, i):
                    return dict(
                        fixture[0],
                        asset=asset,
                        timestamp=(
                            dt.datetime(2026, 1, 1) + dt.timedelta(seconds=i * 10)
                        ).isoformat(),
                        TP2=1.0 + i % 5,
                    )

                for explain in (False, True):
                    for size, workers in [(1, 1), (8, 1), (1, 4)]:
                        latency = []
                        elapsed = 0
                        rss = []
                        with ThreadPoolExecutor(workers) as pool:
                            for rep in range(3):
                                assets = [
                                    f"bench-{explain}-{size}-{workers}-{rep}-{w}"
                                    for w in range(workers)
                                ]
                                for a in assets:
                                    client.post(
                                        url + "/batch",
                                        json=[row(a, i) for i in range(7)],
                                    ).raise_for_status()
                                work = []
                                for j in range(24 // workers):
                                    work.append(
                                        [
                                            (
                                                [
                                                    row(a, 7 + j * size + i)
                                                    for i in range(size)
                                                ]
                                                if size > 1
                                                else row(a, 7 + j)
                                            )
                                            for a in assets
                                        ]
                                    )
                                t = now()
                                for group in work:
                                    latency.extend(
                                        pool.map(lambda x: call(x, explain), group)
                                    )
                                elapsed += now() - t
                                rss.append(proc.memory_info().rss)
                        measurements.append(
                            dict(
                                explain=explain,
                                batch=size,
                                clients=workers,
                                calls=len(latency),
                                rows=len(latency) * size,
                                median_ms=float(np.median(latency)),
                                p95_ms=float(np.percentile(latency, 95)),
                                p99_ms=float(np.percentile(latency, 99)),
                                rows_s=len(latency) * size / elapsed,
                                rss_bytes=rss,
                                latency_ms=latency,
                            )
                        )
                        print(
                            {
                                k: v
                                for k, v in measurements[-1].items()
                                if not isinstance(v, list)
                            },
                            flush=True,
                        )
                save(
                    "performance",
                    dict(
                        init_seconds=init,
                        first_ms=first_ms,
                        python=sys.version,
                        platform=platform.platform(),
                        cpu=platform.processor(),
                        logical=psutil.cpu_count(),
                        memory=psutil.virtual_memory().total,
                        packages={
                            k: version(k)
                            for k in [
                                "fastapi",
                                "starlette",
                                "pydantic",
                                "uvicorn",
                                "httpx",
                                "numpy",
                                "scikit-learn",
                                "pandas",
                                "xgboost",
                            ]
                        },
                        models=config.enabled,
                        repetitions=3,
                        measurements=measurements,
                    ),
                )
        finally:
            server.should_exit = True
            thread.join(20)
            assert not thread.is_alive()


if __name__ == "__main__":
    main()
