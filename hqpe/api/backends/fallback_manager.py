
from hqpe.api.backends.qiskit_backend import QiskitBackend
from hqpe.api.backends.cudaq_backend import CudaQBackend


class FallbackManager:
    """Select execution backends and handle unavailable backends."""

    BACKENDS = {
        "qiskit": QiskitBackend,
        "cudaq": CudaQBackend,
    }

    @classmethod
    def execute(cls, request, allow_fallback=True):
        requested = request.backend.lower()

        if requested not in cls.BACKENDS:
            raise ValueError(
                f"Unsupported backend: {requested}"
            )

        backend_class = cls.BACKENDS[requested]

        # Use the requested backend when available.
        if backend_class.is_available():
            return backend_class.execute(request)

        # Only CUDA-Q has a configured Qiskit fallback.
        if requested == "cudaq" and allow_fallback:
            if not QiskitBackend.is_available():
                raise RuntimeError(
                    "CUDA-Q is unavailable and Qiskit "
                    "fallback is also unavailable."
                )

            result = QiskitBackend.execute(request)

            result["requested_backend"] = "cudaq"
            result["fallback_used"] = True
            result["fallback_reason"] = (
                "CUDA-Q is not installed or cannot be imported."
            )

            return result

        raise RuntimeError(
            f"Requested backend '{requested}' is unavailable."
        )
