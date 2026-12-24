
import importlib
import time


class CudaQBackend:
    """
    Experimental HQPE CUDA-Q adapter.

    Separates package availability, target discovery,
    GPU visibility and actual execution validation.
    """

    NAME = "cudaq"
    DISPLAY_NAME = "cudaq"

    @classmethod
    def _load_cudaq(cls):
        try:
            return importlib.import_module("cudaq")
        except Exception as error:
            raise RuntimeError(
                "CUDA-Q could not be imported: " + str(error)
            ) from error

    @classmethod
    def _get_active_target(cls, cudaq):
        target = cudaq.get_target()

        return {
            "name": str(getattr(target, "name", "unknown")),
            "platform": str(getattr(target, "platform", "unknown")),
            "simulator": str(getattr(target, "simulator", "unknown")),
        }

    @classmethod
    def is_available(cls):
        """
        Checks whether CUDA-Q imports and has an active target.

        This does not guarantee GPU availability.
        """
        try:
            cudaq = cls._load_cudaq()
            cls._get_active_target(cudaq)
            return True
        except Exception:
            return False

    @classmethod
    def _get_targets(cls, cudaq):
        targets = []

        try:
            available_targets = cudaq.get_targets()

            for target in available_targets:
                targets.append({
                    "name": str(
                        getattr(target, "name", "unknown")
                    ),
                    "platform": str(
                        getattr(target, "platform", "unknown")
                    ),
                    "simulator": str(
                        getattr(target, "simulator", "unknown")
                    ),
                })

        except Exception:
            pass

        return targets

    @classmethod
    def _get_gpu_count(cls, cudaq):
        try:
            return int(cudaq.num_available_gpus())
        except Exception:
            return None

    @classmethod
    def _run_smoke_test(cls, cudaq, target_name):
        """
        Runs a small one-qubit circuit on the currently
        active CUDA-Q target.

        This verifies actual execution, not just importability.
        """

        start = time.perf_counter()

        try:
            kernel = cudaq.make_kernel()
            qubits = kernel.qalloc(1)

            kernel.h(qubits[0])
            kernel.mz(qubits)

            result = cudaq.sample(
                kernel,
                shots_count=32
            )

            counts = {
                str(key): int(value)
                for key, value in result.items()
            }

            total_shots = sum(counts.values())

            if total_shots != 32:
                raise RuntimeError(
                    "Smoke test returned an unexpected shot count."
                )

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            return {
                "passed": True,
                "target": target_name,
                "shots": total_shots,
                "execution_ms": round(elapsed_ms, 4),
                "error": None,
            }

        except Exception as error:
            return {
                "passed": False,
                "target": target_name,
                "shots": 0,
                "execution_ms": None,
                "error": str(error),
            }

    @classmethod
    def diagnostics(cls, run_test=True):
        """
        Full CUDA-Q capability report.

        run_test=True executes a small validation circuit
        on the currently active target.
        """

        try:
            cudaq = cls._load_cudaq()

        except RuntimeError as error:
            return {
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
                    "error": "CUDA-Q is unavailable."
                },
                "error": str(error),
            }

        active_target = None
        target_error = None

        try:
            active_target = cls._get_active_target(cudaq)

        except Exception as error:
            target_error = str(error)

        targets = cls._get_targets(cudaq)
        gpu_count = cls._get_gpu_count(cudaq)

        # These are candidate names only, not proof that
        # GPU execution has been validated.
        gpu_candidates = [
            target["name"]
            for target in targets
            if any(
                marker in (
                    target["name"] + " " +
                    target["platform"] + " " +
                    target["simulator"]
                ).lower()
                for marker in ("nvidia", "gpu", "cuda")
            )
        ]

        if gpu_count is None:
            gpu_status = "unknown"

        elif gpu_count == 0:
            gpu_status = "no CUDA-Q-visible GPUs detected"

        else:
            gpu_status = (
                str(gpu_count) +
                " GPU(s) detected; target execution not yet verified"
            )

        if active_target is not None and run_test:
            execution_test = cls._run_smoke_test(
                cudaq,
                active_target["name"]
            )

        else:
            execution_test = {
                "passed": False,
                "target": (
                    active_target["name"]
                    if active_target else None
                ),
                "shots": 0,
                "execution_ms": None,
                "error": (
                    "No active target available."
                    if active_target
                    is None
                    else "Execution test was not requested."
                ),
            }

        return {
            "name": "cudaq",
            "installed": True,
            "importable": True,
            "available": active_target is not None,
            "active_target": active_target,
            "targets": targets,
            "target_count": len(targets),
            "gpu_count": gpu_count,
            "gpu_status": gpu_status,
            "gpu_target_candidates": gpu_candidates,
            "execution_test": execution_test,
            "error": target_error,
        }

    @classmethod
    def execute(cls, request, target_name=None):
        """
        Execute an HQPE circuit through CUDA-Q.

        Optional target_name changes CUDA-Q's process-wide target.
        """

        cudaq = cls._load_cudaq()

        if target_name:
            cudaq.set_target(target_name)

        start = time.perf_counter()

        kernel = cudaq.make_kernel()
        qubits = kernel.qalloc(request.qubits)

        for instruction in request.gates:
            gate = instruction.gate
            target = instruction.target

            if target < 0 or target >= request.qubits:
                raise ValueError(
                    f"Target qubit {target} does not exist."
                )

            if gate == "H":
                kernel.h(qubits[target])

            elif gate == "X":
                kernel.x(qubits[target])

            elif gate == "Y":
                kernel.y(qubits[target])

            elif gate == "Z":
                kernel.z(qubits[target])

            elif gate == "RX":
                angle = (
                    instruction.angle
                    if instruction.angle is not None
                    else 1.5707963267948966
                )
                kernel.rx(angle, qubits[target])

            elif gate == "CX":
                control = instruction.control

                if (
                    control is None
                    or control < 0
                    or control >= request.qubits
                ):
                    raise ValueError(
                        "Invalid CX control qubit."
                    )

                if control == target:
                    raise ValueError(
                        "CX control and target must differ."
                    )

                kernel.cx(
                    qubits[control],
                    qubits[target]
                )

            else:
                raise ValueError(
                    f"Unsupported gate: {gate}"
                )

        kernel.mz(qubits)

        result = cudaq.sample(
            kernel,
            shots_count=request.shots
        )

        counts = {
            str(key): int(value)
            for key, value in result.items()
        }

        probabilities = {
            key: value / request.shots
            for key, value in counts.items()
        }

        elapsed_ms = (
            time.perf_counter() - start
        ) * 1000

        return {
            "status": "success",
            "backend": cls.DISPLAY_NAME,
            "qubits": request.qubits,
            "shots": request.shots,
            "counts": counts,
            "probabilities": probabilities,
            "execution_ms": round(elapsed_ms, 4),
        }
