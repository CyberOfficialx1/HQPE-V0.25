
from hqpe.api.backends.fallback_manager import FallbackManager
from hqpe.api.schemas import ExecutionRequest


def execute_circuit(
    request: ExecutionRequest,
    allow_fallback: bool = True,
):
    """
    HQPE v0.25 Multi-Backend Execution Controller.

    Delegates quantum execution to the selected backend
    through the central FallbackManager.
    """

    return FallbackManager.execute(
        request=request,
        allow_fallback=allow_fallback,
    )
