"""Start a real ASGI server and verify HTTP liveness without external services."""

import json
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen


def main() -> None:
    """Probe a temporary localhost server and always shut down its process."""
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ]
    )
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise SystemExit("ASGI server exited before becoming healthy")
            try:
                with urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as response:
                    if response.status == 200 and json.load(response) == {
                        "status": "ok"
                    }:
                        with urlopen(f"http://127.0.0.1:{port}/", timeout=1) as landing:
                            if landing.status != 200 or not landing.url.endswith(
                                "/docs"
                            ):
                                raise SystemExit(
                                    "Service root did not redirect to API docs"
                                )
                        print(
                            "HTTP startup, root navigation, and health smoke check passed."
                        )
                        return
            except URLError, TimeoutError:
                time.sleep(0.1)
        raise SystemExit("ASGI server did not become healthy within 15 seconds")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()
