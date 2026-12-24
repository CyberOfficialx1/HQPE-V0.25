
import time

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


class QiskitBackend:
    """HQPE execution adapter for Qiskit Statevector."""

    NAME = "qiskit"
    DISPLAY_NAME = "qiskit-statevector"
    EXECUTION_TYPE = "cpu"

    @classmethod
    def is_available(cls) -> bool:
        try:
            import qiskit
            from qiskit.quantum_info import Statevector
            return True
        except ImportError:
            return False

    @classmethod
    def execute(cls, request):
        if not cls.is_available():
            raise RuntimeError(
                "Qiskit is not installed or cannot be imported."
            )

        start = time.perf_counter()

        circuit = QuantumCircuit(request.qubits)

        for instruction in request.gates:
            gate = instruction.gate
            target = instruction.target

            if target >= request.qubits:
                raise ValueError(
                    f"Target qubit {target} does not exist."
                )

            if gate == "H":
                circuit.h(target)

            elif gate == "X":
                circuit.x(target)

            elif gate == "Y":
                circuit.y(target)

            elif gate == "Z":
                circuit.z(target)

            elif gate == "RX":
                angle = (
                    instruction.angle
                    if instruction.angle is not None
                    else 1.5707963267948966
                )
                circuit.rx(angle, target)

            elif gate == "CX":
                control = instruction.control

                if control is None or control >= request.qubits:
                    raise ValueError("Invalid CX control qubit.")

                if control == target:
                    raise ValueError(
                        "CX control and target must differ."
                    )

                circuit.cx(control, target)

            else:
                raise ValueError(f"Unsupported gate: {gate}")

        state = Statevector.from_instruction(circuit)
        raw_counts = state.sample_counts(shots=request.shots)

        counts = {
            str(key): int(value)
            for key, value in raw_counts.items()
        }

        # These are sampled frequencies, not exact
        # theoretical statevector probabilities.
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
