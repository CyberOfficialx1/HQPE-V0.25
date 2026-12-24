
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class GateInstruction(BaseModel):
    gate: Literal["H", "X", "Y", "Z", "RX", "CX"]
    target: int = Field(ge=0)
    control: int | None = Field(default=None, ge=0)
    angle: float | None = None

    @model_validator(mode="after")
    def validate_gate(self):
        if self.gate == "CX":
            if self.control is None:
                raise ValueError("CX requires a control qubit")
            if self.control == self.target:
                raise ValueError("Control and target must differ")
        elif self.control is not None:
            raise ValueError("Only CX accepts a control qubit")
        return self


class ExecutionRequest(BaseModel):
    qubits: int = Field(ge=1, le=20)
    gates: list[GateInstruction] = Field(max_length=500)
    backend: Literal["qiskit", "cudaq"] = "qiskit"
    shots: int = Field(default=1000, ge=100, le=100000)


class ExecutionResponse(BaseModel):
    status: str
    backend: str
    qubits: int
    shots: int
    counts: dict[str, int]
    probabilities: dict[str, float]
    execution_ms: float
