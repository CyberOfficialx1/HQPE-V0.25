
import time
import warnings

from qiskit import QuantumCircuit

from hqpe.api.schemas import ExecutionRequest, GateInstruction
from hqpe.api.execution import execute_circuit

from hqpe.modules.studio import attach_studio


VERSION = 0.25


class HQPERegister:
    """
    HQPE quantum register.

    All circuit execution is delegated to the central
    HQPE execution controller and FallbackManager.
    """

    def __init__(
        self,
        qubits: int,
        circuit=None,
        backend: str = "qiskit",
    ):
        if not isinstance(qubits, int) or qubits < 1:
            raise ValueError("Qubit count must be a positive integer.")

        self.qubits = qubits
        self._circuit = circuit
        self.backend = backend.lower()
        self.last_result = None

    def _convert_circuit(self):
        """Convert a supported Qiskit circuit into HQPE instructions."""

        if self._circuit is None:
            raise RuntimeError("No quantum circuit is attached to this register.")

        instructions = []

        for item in self._circuit.data:
            operation = item.operation
            name = operation.name.lower()

            if name == "barrier":
                continue

            qubit_indices = [
                self._circuit.find_bit(qubit).index
                for qubit in item.qubits
            ]

            if name in ("h", "x", "y", "z"):
                instructions.append(
                    GateInstruction(
                        gate=name.upper(),
                        target=qubit_indices[0],
                    )
                )

            elif name == "rx":
                instructions.append(
                    GateInstruction(
                        gate="RX",
                        target=qubit_indices[0],
                        angle=float(operation.params[0]),
                    )
                )

            elif name == "cx":
                instructions.append(
                    GateInstruction(
                        gate="CX",
                        control=qubit_indices[0],
                        target=qubit_indices[1],
                    )
                )

            else:
                raise ValueError(
                    f"Unsupported circuit operation: '{name}'."
                )

        return instructions

    def measure_result(
        self,
        shots: int = 1000,
        backend: str = None,
        allow_fallback: bool = True,
        auto_mitigate: bool = False,
        auto_uncompute: bool = False,
    ) -> dict:
        """
        Execute the circuit through HQPE's central execution system.

        Returns the complete execution response, including
        backend and fallback metadata.
        """

        target = (backend or self.backend).lower()

        if auto_mitigate:
            warnings.warn(
                "Automatic error mitigation is not implemented yet.",
                RuntimeWarning,
                stacklevel=2,
            )

        if auto_uncompute:
            warnings.warn(
                "Automatic ancilla uncomputation is not implemented yet.",
                RuntimeWarning,
                stacklevel=2,
            )

        gates = self._convert_circuit()

        request = ExecutionRequest(
            qubits=self.qubits,
            gates=gates,
            backend=target,
            shots=shots,
        )

        start = time.perf_counter()

        result = execute_circuit(
            request=request,
            allow_fallback=allow_fallback,
        )

        result["module"] = "entanglement"
        result["module_version"] = VERSION

        self.last_result = result

        elapsed = (time.perf_counter() - start) * 1000

        print(
            f"[HQPE | {result['backend']}] "
            f"{shots} shots | "
            f"{elapsed:.2f}ms"
        )

        if result.get("fallback_used"):
            print(
                "[HQPE Notice] Backend fallback: "
                f"{result.get('fallback_reason')}"
            )

        return result

    def measure(
        self,
        shots: int = 1000,
        backend: str = None,
        auto_mitigate: bool = False,
        auto_uncompute: bool = False,
        allow_fallback: bool = True,
    ) -> dict:
        """
        Backward-compatible measurement method.

        Returns measurement counts, as the previous implementation did.
        Full execution metadata remains available through last_result.
        """

        result = self.measure_result(
            shots=shots,
            backend=backend,
            allow_fallback=allow_fallback,
            auto_mitigate=auto_mitigate,
            auto_uncompute=auto_uncompute,
        )

        return result["counts"]

    def to_qiskit(self):
        """Return the underlying Qiskit circuit."""
        return self._circuit

    def __repr__(self):
        return (
            f"<HQPERegister qubits={self.qubits} "
            f"backend='{self.backend}'>"
        )


def create_bell_pair(
    qubits: int = 2,
    backend: str = "qiskit",
) -> HQPERegister:
    """
    Create an entangled register.

    Two qubits produce a Bell state.
    Three or more qubits produce a GHZ-style state.
    """

    if qubits < 2:
        raise ValueError(
            "[HQPE Physics Guardrail] "
            "Entanglement requires at least 2 qubits."
        )

    circuit = QuantumCircuit(qubits)
    circuit.h(0)

    for index in range(qubits - 1):
        circuit.cx(index, index + 1)

    return HQPERegister(
        qubits=qubits,
        circuit=circuit,
        backend=backend,
    )


def from_circuit(
    circuit,
    backend: str = "qiskit",
) -> HQPERegister:
    """Wrap a custom Qiskit QuantumCircuit in an HQPERegister."""

    if not isinstance(circuit, QuantumCircuit):
        raise TypeError(
            "from_circuit() requires a Qiskit QuantumCircuit."
        )

    return HQPERegister(
        qubits=circuit.num_qubits,
        circuit=circuit,
        backend=backend,
    )


# Preserve the browser Studio integration.
attach_studio(HQPERegister)
