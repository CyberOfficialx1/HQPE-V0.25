
(function () {
    "use strict";

    const API_URL = "/execute";
    const BACKENDS_URL = "/backends";

    let executionTimer = null;
    let requestNumber = 0;
    let backendDiagnostics = null;

    const statusBox = document.getElementById("executionStatus");
    const resultsBox = document.getElementById("probs");
    const shotsBox = document.getElementById("proShots");
    const backendSelect = document.getElementById("backendSelect");
    const backendInfo = document.getElementById("backendInfo");
    const backendStatus = document.getElementById("backendStatus");
    const executionDetails = document.getElementById("executionDetails");

    function setStatus(message, color) {
        statusBox.textContent = message;
        statusBox.style.color = color || "#94a3b8";
    }

    function setBackendStatus(message, type) {
        backendStatus.textContent = message;
        backendStatus.className = "backend-status " + (type || "");
    }

    function getCircuit() {
        const gates = [];

        for (let s = 0; s < STEPS; s++) {
            for (let q = 0; q < numQubits; q++) {

                const gate = grid[q][s];

                if (!gate || gate === "CX_TARG") {
                    continue;
                }

                if (gate === "CX_CTRL") {
                    if (q + 1 >= numQubits) {
                        throw new Error("Invalid CNOT target.");
                    }

                    gates.push({
                        gate: "CX",
                        control: q,
                        target: q + 1
                    });

                    continue;
                }

                const instruction = {
                    gate: gate,
                    target: q
                };

                if (gate === "RX") {
                    instruction.angle = Math.PI / 2;
                }

                gates.push(instruction);
            }
        }

        return {
            qubits: numQubits,
            gates: gates,
            backend: backendSelect.value,
            shots: Number(shotsBox.value)
        };
    }

    function updateGeneratedCode(payload) {
        const lines = [
            "# HQPE generated Qiskit reference circuit",
            "# This standalone example uses Qiskit Statevector.",
            "",
            "import hqpe",
            "from qiskit import QuantumCircuit",
            "",
            'ent = hqpe.install("entanglement", version=0.23)',
            "",
            "qc = QuantumCircuit(" + payload.qubits + ")",
            ""
        ];

        payload.gates.forEach(function (instruction) {
            const gate = instruction.gate;
            const target = instruction.target;

            if (gate === "CX") {
                lines.push(
                    "qc.cx(" +
                    instruction.control +
                    ", " +
                    target +
                    ")"
                );
            } else if (gate === "RX") {
                lines.push(
                    "qc.rx(" +
                    instruction.angle +
                    ", " +
                    target +
                    ")"
                );
            } else {
                lines.push(
                    "qc." + gate.toLowerCase() + "(" + target + ")"
                );
            }
        });

        lines.push("");
        lines.push(
            'reg = ent.from_circuit(qc, backend="qiskit")'
        );
        lines.push(
            "counts = reg.measure(shots=" + payload.shots + ")"
        );
        lines.push("print(counts)");

        document.getElementById("codeOut").textContent =
            lines.join("\n");
    }

    function displayResults(data, requestedBackend) {
        resultsBox.innerHTML = "";

        const shots = data.shots;
        const dimension = 1 << data.qubits;

        // Reverse Qiskit bitstrings to match HQPE's q0-leftmost display.
        const normalizedCounts = {};

        Object.keys(data.counts).forEach(function (key) {
            const normalizedKey = key.split("").reverse().join("");

            normalizedCounts[normalizedKey] =
                (normalizedCounts[normalizedKey] || 0) +
                data.counts[key];
        });

        for (let i = 0; i < dimension; i++) {
            const bits = i.toString(2).padStart(data.qubits, "0");
            const count = normalizedCounts[bits] || 0;
            const percentage = (count / shots) * 100;

            const row = document.createElement("div");
            row.className = "bar-row";

            const label = document.createElement("span");
            label.className = "b-lbl";
            label.textContent = "|" + bits + ">";

            const track = document.createElement("div");
            track.className = "track";

            const fill = document.createElement("div");
            fill.className = "fill";
            fill.style.width = percentage + "%";

            track.appendChild(fill);

            const value = document.createElement("span");
            value.className = "b-val";
            value.textContent =
                count + " (" + percentage.toFixed(1) + "%)";

            row.appendChild(label);
            row.appendChild(track);
            row.appendChild(value);

            resultsBox.appendChild(row);
        }

        const fallbackUsed = data.fallback_used === true;
        const actualBackend = data.backend || "Unknown";

        executionDetails.textContent =
            "Requested backend: " + requestedBackend +
            "\nActual backend: " + actualBackend +
            "\nFallback: " + (fallbackUsed ? "YES" : "NO") +
            (fallbackUsed
                ? "\nFallback reason: " +
                  (data.fallback_reason || "Backend unavailable.")
                : "");

        if (fallbackUsed) {
            setStatus(
                "EXECUTED WITH FALLBACK | " +
                actualBackend +
                " | " +
                data.execution_ms +
                " ms | " +
                shots +
                " shots",
                "#fbbf24"
            );
        } else {
            setStatus(
                "SUCCESS | " +
                actualBackend +
                " | " +
                data.execution_ms +
                " ms | " +
                shots +
                " shots",
                "#34d399"
            );
        }
    }

    async function executeCircuit() {
        const currentRequest = ++requestNumber;

        try {
            const payload = getCircuit();

            updateGeneratedCode(payload);

            setStatus(
                "Executing circuit through HQPE backend manager..."
            );

            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (currentRequest !== requestNumber) {
                return;
            }

            if (!response.ok) {
                throw new Error(
                    data.detail || "API execution failed."
                );
            }

            displayResults(data, payload.backend);

        } catch (error) {
            if (currentRequest !== requestNumber) {
                return;
            }

            setStatus(
                "ERROR | " + error.message,
                "#fb7185"
            );

            executionDetails.textContent =
                "Execution failed.\n" + error.message;
        }
    }

    // Retrieve live backend availability from the HQPE API.
    window.proLoadBackends = async function () {
        try {
            setBackendStatus(
                "Retrieving backend diagnostics...",
                ""
            );

            const response = await fetch(BACKENDS_URL, {
                headers: {
                    "Accept": "application/json"
                }
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Backend diagnostics unavailable."
                );
            }

            backendDiagnostics = data;

            const qiskit = data.backends.qiskit;
            const cudaq = data.backends.cudaq;

            const qiskitAvailable = qiskit.available === true;
            const cudaqAvailable = cudaq.available === true;

            // Keep unavailable CUDA-Q selectable so users can
            // deliberately test the configured Qiskit fallback.
            backendSelect.innerHTML = "";

            const qiskitOption = document.createElement("option");
            qiskitOption.value = "qiskit";
            qiskitOption.textContent = qiskitAvailable
                ? "Qiskit Statevector (CPU) - Available"
                : "Qiskit Statevector (CPU) - Unavailable";
            backendSelect.appendChild(qiskitOption);

            const cudaqOption = document.createElement("option");
            cudaqOption.value = "cudaq";
            cudaqOption.textContent = cudaqAvailable
                ? "NVIDIA CUDA-Q - Available"
                : "NVIDIA CUDA-Q - Unavailable (Fallback possible)";
            backendSelect.appendChild(cudaqOption);

            // Select the backend reported by HQPE as its default.
            backendSelect.value = data.default_backend || "qiskit";

            backendInfo.textContent =
                "Qiskit: " +
                (qiskitAvailable ? "Available" : "Unavailable") +
                " | CUDA-Q: " +
                (cudaqAvailable ? "Available" : "Not installed") +
                " | Default: " +
                (data.default_backend || "None");

            if (cudaqAvailable) {
                setBackendStatus(
                    "Backend diagnostics loaded. CUDA-Q is importable. GPU target availability should be checked separately.",
                    "success"
                );
            } else {
                setBackendStatus(
                    "Diagnostics loaded. CUDA-Q is unavailable in this environment. Selecting it will request execution through the configured fallback manager.",
                    "warning"
                );
            }

        } catch (error) {
            backendInfo.textContent =
                "Unable to retrieve backend information.";

            setBackendStatus(
                "BACKEND ERROR | " + error.message,
                "error"
            );
        }
    };

    function scheduleExecution() {
        clearTimeout(executionTimer);

        executionTimer = setTimeout(function () {
            executeCircuit();
        }, 350);
    }

    window.proRender = function () {
        clearTimeout(executionTimer);
        executeCircuit();
    };

    window.proCopyCode = async function () {
        try {
            await navigator.clipboard.writeText(
                document.getElementById("codeOut").textContent
            );

            setStatus(
                "Python code copied to clipboard.",
                "#34d399"
            );
        } catch (error) {
            setStatus(
                "Clipboard unavailable: " + error.message,
                "#fb7185"
            );
        }
    };

    // Reload backend information.
    document.getElementById("refreshBackends")
        .addEventListener("click", window.proLoadBackends);

    // Changing backend triggers a new execution.
    backendSelect.addEventListener("change", function () {
        if (backendDiagnostics) {
            const selected = backendSelect.value;
            const info = backendDiagnostics.backends[selected];

            if (info && !info.available) {
                setBackendStatus(
                    selected.toUpperCase() +
                    " is unavailable. HQPE will attempt the configured fallback.",
                    "warning"
                );
            } else {
                setBackendStatus(
                    selected.toUpperCase() +
                    " selected.",
                    "success"
                );
            }
        }

        scheduleExecution();
    });

    shotsBox.addEventListener("change", scheduleExecution);

    // Connect existing Studio controls to Python execution.
    const originalToggleSlot = window.toggleSlot;

    window.toggleSlot = function (q, s) {
        originalToggleSlot(q, s);
        scheduleExecution();
    };

    const originalApplyPreset = window.applyPreset;

    window.applyPreset = function () {
        originalApplyPreset();
        scheduleExecution();
    };

    const originalResetGrid = window.resetGrid;

    window.resetGrid = function () {
        originalResetGrid();
        scheduleExecution();
    };

    // Initial startup.
    window.proLoadBackends();
    window.proRender();

})();
