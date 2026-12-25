# HQPE — Hybrid Quantum Processing Environment

**Version:** 0.25.0  
**Status:** Experimental Development  
**Language:** Python

## Overview

HQPE (Hybrid Quantum Processing Environment) is an experimental, modular quantum-computing environment designed to bring quantum circuit construction, simulation, and backend management together through a unified execution architecture.

The project focuses on simplifying interaction with different quantum-computing technologies through a central execution layer, supported by backend adapters, fallback management, and an interactive browser-based Studio.

HQPE is being developed with the long-term goal of creating a flexible environment capable of connecting multiple quantum-computing backends through a consistent interface.

## Features

- **Modular Architecture** — Independent components organised around a central Python package.
- **Quantum Circuit Execution** — Construct and execute quantum circuits through HQPE.
- **Qiskit Integration** — CPU-based simulation using Qiskit Statevector.
- **CUDA-Q Integration** — Experimental backend adapter for NVIDIA CUDA-Q.
- **Fallback Management** — Redirects execution to an available backend when the requested backend is unavailable and fallback is enabled.
- **Interactive Studio** — Browser-based quantum circuit construction and execution interface.
- **FastAPI Integration** — API connecting the Studio to the quantum execution layer.
- **Backend Diagnostics** — Backend availability and execution-readiness information.

## Architecture

HQPE uses a modular execution architecture.

| Component | Responsibility |
|---|---|
| Core Package | Main package interface and module registration |
| Entanglement | Quantum circuit construction and execution interface |
| API | Handles execution requests |
| Backend Manager | Backend selection and diagnostics |
| Fallback Manager | Manages unavailable backend requests |
| Qiskit Backend | CPU-based quantum simulation |
| CUDA-Q Backend | Experimental CUDA-Q integration |
| Studio | Interactive browser interface |

## Execution Backends

### Qiskit Statevector

The currently verified execution backend.

- CPU-based quantum simulation.
- Supports implemented gates including H, X, Y, Z, RX and CX.
- Supports statevector-based execution and measurement sampling.

### NVIDIA CUDA-Q

An experimental backend adapter designed for CUDA-Q integration.

The adapter has been implemented but has not yet been locally validated in the development environment.

## Fallback Management

HQPE includes a central fallback mechanism.

When a requested backend is unavailable, the execution manager can redirect the request to another available backend when fallback is permitted.

Execution results include information about the requested backend, actual backend, and whether fallback occurred.

## Interactive Studio

HQPE includes a browser-based Studio connected to its FastAPI execution service.

Current functionality includes:

- Quantum circuit construction.
- Qubit configuration.
- Gate selection.
- Backend selection.
- Circuit execution.
- Measurement result visualisation.
- Backend diagnostics.

The Studio communicates with the HQPE execution API through a local server.

## Installation

Clone the repository:

```bash
git clone https://github.com/CyberOfficialx1/HQPE-V0.25/tree/main
cd hqpe-project
```

Install the required dependencies according to the project's dependency configuration.

## Basic Usage

```python
import hqpe

ent = hqpe.install("entanglement", version=0.25)

register = ent.create_bell_pair(
    qubits=3,
    backend="qiskit"
)

result = register.measure(shots=1000)

print(result)
print(register.last_result)
```

## Running the Studio

Start the HQPE FastAPI server using the project's Studio entry point.

Once running, the Studio is available locally at:

```text
http://127.0.0.1:8000/studio
```

## Development Status

| Component | Status |
|---|---|
| Core package | Implemented |
| Module registration | Implemented |
| Qiskit Statevector | Verified |
| FastAPI execution API | Implemented |
| Browser Studio integration | Verified |
| Backend diagnostics | Implemented |
| Fallback management | Verified |
| CUDA-Q adapter | Implemented, locally unverified |
| Automated regression testing | Pending |

## Project Roadmap

Future development aims to expand HQPE through:

- Additional quantum execution backends.
- Improved backend interoperability.
- GPU-accelerated execution.
- Advanced quantum simulation capabilities.
- Expanded circuit construction functionality.
- Improved execution and resource management.

## Licence and Ownership

HQPE is proprietary software developed as an independent quantum-computing project.

The repository is publicly accessible, but access is subject to the restrictions in the accompanying proprietary licence.

Personal educational use is permitted under the terms of that licence. Modification, redistribution, commercial use, and other restricted activities require prior written permission from the Copyright Holder.

See [LICENSE](LICENSE.md) for the complete terms.

**Copyright (c) 2026 Jake Gras (CyberOfficialx1). All Rights Reserved.**
