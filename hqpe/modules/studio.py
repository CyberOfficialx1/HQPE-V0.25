
import webbrowser
import urllib.request
import urllib.error


STUDIO_URL = "http://127.0.0.1:8000/studio"
HEALTH_URL = "http://127.0.0.1:8000/health"


def _server_available():
    """Check whether the HQPE API server is responding."""

    try:
        with urllib.request.urlopen(
            HEALTH_URL,
            timeout=2
        ) as response:
            return response.status == 200

    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def attach_studio(register_cls):
    """Attach the HQPE Studio browser launcher."""

    def inspect(self, shots: int = 1000):
        if shots < 100 or shots > 100000:
            raise ValueError(
                "Shots must be between 100 and 100000."
            )

        print("[HQPE Studio] Checking API server...")

        if not _server_available():
            raise RuntimeError(
                "HQPE API server is not running.\n"
                "Start it using:\n"
                "python -m uvicorn hqpe.api.server:app "
                "--host 127.0.0.1 --port 8000"
            )

        print("[HQPE Studio] API server connected.")
        print(f"[HQPE Studio] Requested shots: {shots}")
        print("[HQPE Studio] Opening Quantum Sandbox...")

        opened = webbrowser.open(STUDIO_URL)

        if not opened:
            print(
                "[HQPE Studio] Browser did not open automatically."
            )
            print(f"Open manually: {STUDIO_URL}")

        return {
            "status": "success",
            "studio_url": STUDIO_URL,
            "shots": shots,
        }

    register_cls.inspect = inspect
