
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from hqpe.api.backends.manager import BackendManager
from hqpe.api.schemas import ExecutionRequest
from hqpe.api.execution import execute_circuit


HQPE_ROOT = Path(__file__).resolve().parents[1]
STUDIO_HTML = HQPE_ROOT / "modules" / "studio_ui.html"

HQPE_VERSION = "0.25.0"

app = FastAPI(
    title="HQPE Execution API",
    description="Hybrid Quantum Processing Environment",
    version=HQPE_VERSION,
)

# Serve HQPE modules and frontend assets.
app.mount(
    "/hqpe",
    StaticFiles(directory=str(HQPE_ROOT)),
    name="hqpe",
)


@app.get("/")
def root():
    diagnostics = BackendManager.diagnostics(
        run_cudaq_test=False
    )

    return {
        "name": "HQPE",
        "version": HQPE_VERSION,
        "status": "online",
        "default_backend": diagnostics["default_backend"],
        "backend_count": diagnostics["backend_count"],
        "studio": "/studio",
        "backends": "/backends",
        "health": "/health",
        "api_docs": "/docs",
    }


@app.get("/health")
def health():
    diagnostics = BackendManager.diagnostics(
        run_cudaq_test=False
    )

    default_backend = diagnostics["default_backend"]

    return {
        "status": "healthy",
        "runtime": "HQPE",
        "version": HQPE_VERSION,
        "execution_ready": default_backend is not None,
        "default_backend": default_backend,
    }


@app.get("/backends")
def backend_diagnostics():
    return BackendManager.diagnostics(
        run_cudaq_test=True
    )


@app.get("/studio")
def studio():
    if not STUDIO_HTML.exists():
        raise HTTPException(
            status_code=404,
            detail="HQPE Studio HTML file not found.",
        )

    return FileResponse(STUDIO_HTML)


@app.post("/execute")
def execute(request: ExecutionRequest):
    try:
        return execute_circuit(request)

    except NotImplementedError as error:
        raise HTTPException(
            status_code=501,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected HQPE execution error occurred.",
        )
