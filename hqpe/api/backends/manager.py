from hqpe.api.backends.qiskit_backend import QiskitBackend
from hqpe.api.backends.cudaq_backend import CudaQBackend


class BackendManager:
    """
    Central HQPE backend diagnostics and availability manager.

    Separates package availability, target availability,
    GPU detection, and successful execution validation.
    """

    @classmethod
    def diagnostics(cls, run_cudaq_test=True):
        # -----------------------------
        # QISKIT DIAGNOSTICS
        # -----------------------------
        try:
            qiskit_available = QiskitBackend.is_available()
            qiskit_error = (
                None if qiskit_available
                else "Qiskit is unavailable or cannot be imported."
            )
        except Exception as error:
            qiskit_available = False
            qiskit_error = str(error)

        qiskit_info = {
            "name": "qiskit",
            "installed": qiskit_available,
            "importable": qiskit_available,
            "available": qiskit_available,
            "execution_ready": qiskit_available,
            "active_target": "qiskit-statevector",
            "targets": [],
            "target_count": 0,
            "gpu_count": None,
            "gpu_status": "not applicable - CPU backend",
            "execution_test": {
                "passed": None,
                "error": "No separate Qiskit smoke test was performed."
            },
            "error": qiskit_error,
        }

        # -----------------------------
        # CUDA-Q DIAGNOSTICS
        # -----------------------------
        try:
            cudaq_info = CudaQBackend.diagnostics(
                run_test=run_cudaq_test
            )

        except Exception as error:
            cudaq_info = {
                "name": "cudaq",
                "installed": False,
                "importable": False,
                "available": False,
                "active_target": None,
                "targets": [],
                "target_count": 0,
                "gpu_count": None,
                "gpu_status": "unknown",
                "gpu_target_candidates": [],
                "execution_test": {
                    "passed": False,
                    "target": None,
                    "shots": 0,
                    "execution_ms": None,
                    "error": str(error),
                },
                "error": str(error),
            }

        cudaq_test = cudaq_info.get("execution_test") or {}
        cudaq_available = bool(cudaq_info.get("available", False))

        cudaq_info["execution_ready"] = (
            cudaq_available
            and cudaq_test.get("passed") is True
        )

        # -----------------------------
        # BACKEND REGISTRY
        # -----------------------------
        backends = {
            "qiskit": qiskit_info,
            "cudaq": cudaq_info,
        }

        # -----------------------------
        # DEFAULT BACKEND
        # -----------------------------
        # Preserve Qiskit as the default when available.
        # CUDA-Q is selected only when Qiskit is unavailable
        # and CUDA-Q has passed its execution test.
        if qiskit_available:
            default_backend = "qiskit"

        elif cudaq_info["execution_ready"]:
            default_backend = "cudaq"

        else:
            default_backend = None

        # -----------------------------
        # HQPE DIAGNOSTICS RESPONSE
        # -----------------------------
        return {
            "runtime": "HQPE",
            "diagnostics_version": "1.0",
            "default_backend": default_backend,
            "backend_count": len(backends),
            "backends": backends,
        }

    @classmethod
    def is_available(cls, name: str) -> bool:
        name = name.lower().strip()

        try:
            if name == "qiskit":
                return QiskitBackend.is_available()

            if name == "cudaq":
                return CudaQBackend.is_available()

        except Exception:
            return False

        return False