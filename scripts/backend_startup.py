"""Measure a fresh local Python launch through the first successful readiness response."""
import json
import os
import socket
import subprocess
import sys
import time

import httpx

from scripts.backend_tests import OUT


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    models = ["Global", "LR-B-F1-1h-B"]
    env = dict(os.environ, MACHSENSE_PORT=str(port), MACHSENSE_HOST="127.0.0.1",
               MACHSENSE_ENABLED=json.dumps(models), MACHSENSE_LOG_LEVEL="ERROR")
    with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
        start = time.perf_counter()
        child = subprocess.Popen([sys.executable, "-B", "-m", "api.main"], env=env)
        try:
            while time.perf_counter()-start < 180:
                if child.poll() is not None:
                    raise RuntimeError("Server exited during startup")
                try:
                    response = client.get("/ready", timeout=1)
                except httpx.TransportError:
                    time.sleep(0.05)
                    continue
                response.raise_for_status()
                elapsed = time.perf_counter()-start
                assert response.json()["enabled_count"] == len(models)
                record = dict(seconds_to_ready=elapsed, models=models, status=response.status_code)
                print(record)
                (OUT/"startup.json").write_text(json.dumps(record, indent=2))
                return
            raise TimeoutError("Server did not become ready")
        finally:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=15)


if __name__ == "__main__":
    main()
