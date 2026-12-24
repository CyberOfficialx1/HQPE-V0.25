const STEPS = 9;
let selectedGate = "H";
let numQubits = 3;
let grid = [];

const PRESETS = {
  bell: {
    qubits: 2,
    info: "<strong>Bell Pair (2 Qubits):</strong> Hadamard (H) on q_0 + CNOT creates maximal entanglement - 50% |00> and 50% |11>.",
    setup: function(g) { g[0][0] = "H"; g[0][1] = "CX_CTRL"; g[1][1] = "CX_TARG"; }
  },
  ghz: {
    qubits: 3,
    info: "<strong>GHZ State (3 Qubits):</strong> Tripartite entanglement - all 3 qubits collapse together into |000> or |111>.",
    setup: function(g) { g[0][0] = "H"; g[0][1] = "CX_CTRL"; g[1][1] = "CX_TARG"; g[1][2] = "CX_CTRL"; g[2][2] = "CX_TARG"; }
  },
  teleport: {
    qubits: 3,
    info: "<strong>Quantum Teleportation (QuantumNetwork):</strong> Encodes a payload qubit on q_0 (RX), creates an entangled EPR link between q_1 & q_2, and transfers the state across the circuit!",
    setup: function(g) {
      g[0][0] = "RX"; g[1][1] = "H";
      g[1][2] = "CX_CTRL"; g[2][2] = "CX_TARG";
      g[0][3] = "CX_CTRL"; g[1][3] = "CX_TARG";
      g[0][4] = "H";
      g[1][5] = "CX_CTRL"; g[2][5] = "CX_TARG";
    }
  },
  bird: {
    qubits: 3,
    info: "<strong>Bird Cryptochrome Radical-Pair (Quantum Biology):</strong> Models avian magnetoreception - creates an entangled electron singlet pair (q_0, q_1), applies geomagnetic Zeeman tilt (RX) + nuclear spin coupling (q_2), and measures singlet/triplet yield!",
    setup: function(g) {
      g[0][0] = "X"; g[1][0] = "X"; g[0][1] = "H";
      g[0][2] = "CX_CTRL"; g[1][2] = "CX_TARG";
      g[0][3] = "Z"; g[0][4] = "RX";
      g[1][5] = "CX_CTRL"; g[2][5] = "CX_TARG";
      g[0][6] = "CX_CTRL"; g[1][6] = "CX_TARG";
      g[0][7] = "H";
    }
  }
};

function pickGate(g, btn) {
  selectedGate = g;
  document.querySelectorAll(".gate-btn").forEach(function(b) { b.classList.remove("active"); });
  btn.classList.add("active");
}

function resetGrid() {
  numQubits = parseInt(document.getElementById("qCount").value);
  grid = Array.from({ length: numQubits }, function() { return Array(STEPS).fill(null); });
  document.getElementById("presetInfo").innerHTML = "<strong>Custom Sandbox:</strong> Click any slot on q_0, q_1, or q_2 to place gates and watch probabilities shift live.";
  render();
}

function applyPreset() {
  const p = PRESETS[document.getElementById("presetSelect").value];
  numQubits = p.qubits;
  document.getElementById("qCount").value = String(numQubits);
  grid = Array.from({ length: numQubits }, function() { return Array(STEPS).fill(null); });
  p.setup(grid);
  document.getElementById("presetInfo").innerHTML = p.info;
  render();
}

function toggleSlot(q, s) {
  if (grid[q][s]) {
    if (grid[q][s] === "CX_CTRL" && q + 1 < numQubits) grid[q + 1][s] = null;
    if (grid[q][s] === "CX_TARG" && q - 1 >= 0) grid[q - 1][s] = null;
    grid[q][s] = null;
  } else if (selectedGate === "CX") {
    if (q + 1 >= numQubits) return alert("Place CNOT on a wire that has another qubit below it!");
    grid[q][s] = "CX_CTRL";
    grid[q + 1][s] = "CX_TARG";
  } else {
    grid[q][s] = selectedGate;
  }
  render();
}

function simulate() {
  const dim = 1 << numQubits;
  let re = new Float64Array(dim);
  let im = new Float64Array(dim);
  re[0] = 1.0;
  const invSqrt2 = 1 / Math.sqrt(2);

  for (let s = 0; s < STEPS; s++) {
    for (let q = 0; q < numQubits; q++) {
      const g = grid[q][s];
      if (!g || g === "CX_TARG") continue;
      const bit = 1 << (numQubits - 1 - q);

      for (let i = 0; i < dim; i++) {
        if ((i & bit) !== 0) continue;
        const j = i | bit;
        const r0 = re[i], i0 = im[i], r1 = re[j], i1 = im[j];

        if (g === "H") {
          re[i] = (r0 + r1) * invSqrt2; im[i] = (i0 + i1) * invSqrt2;
          re[j] = (r0 - r1) * invSqrt2; im[j] = (i0 - i1) * invSqrt2;
        } else if (g === "X") {
          re[i] = r1; im[i] = i1;
          re[j] = r0; im[j] = i0;
        } else if (g === "Y") {
          re[i] = i1;  im[i] = -r1;
          re[j] = -i0; im[j] = r0;
        } else if (g === "Z") {
          re[j] = -r1; im[j] = -i1;
        } else if (g === "RX") {
          re[i] = (r0 + i1) * invSqrt2; im[i] = (i0 - r1) * invSqrt2;
re[j] = (r1 + i0) * invSqrt2; im[j] = (i1 - r0) * invSqrt2;
}
}
if (g === "CX_CTRL") {
const tBit = 1 << (numQubits - 1 - (q + 1));
for (let i = 0; i < dim; i++) {
if ((i & bit) !== 0 && (i & tBit) === 0) {
const j = i | tBit;
const tr = re[i], ti = im[i];
re[i] = re[j]; im[i] = im[j];
re[j] = tr;    im[j] = ti;
}
}
}
}
}
return Array.from({ length: dim }, function(_, idx) { return re[idx] * re[idx] + im[idx] * im[idx]; });
}
function render() {
  const board = document.getElementById("board");
  board.innerHTML = "";
  for (let q = 0; q < numQubits; q++) {
    let slotsHtml = "";
    for (let s = 0; s < STEPS; s++) {
      const g = grid[q][s];
      const label = g === "CX_CTRL" ? "●" : g === "CX_TARG" ? "⊕" : (g || "+");
      slotsHtml += '<div class="slot ' + (g || '') + '" onclick="toggleSlot(' + q + ',' + s + ')">' + label + '</div>';
    }
    board.innerHTML += '<div class="wire-row"><div class="q-label">q_' + q + '</div><div class="slots">' + slotsHtml + '</div></div>';
  }

  const probs = simulate();
  const probsBox = document.getElementById("probs");
  probsBox.innerHTML = "";
  probs.forEach(function(p, idx) {
    const bits = idx.toString(2).padStart(numQubits, "0");
    const pct = (p * 100).toFixed(1);
    probsBox.innerHTML += '<div class="bar-row"><span class="b-lbl">|' + bits + '⟩</span><div class="track"><div class="fill" style="width:' + pct + '%"></div></div><span class="b-val">' + pct + '%</span></div>';
  });

  const lines = [
    "import hqpe",
    "",
    'ent = hqpe.install("entanglement", version=0.21)',
    "# HQPE Sandbox Circuit (" + numQubits + " qubits):"
  ];
  for (let s = 0; s < STEPS; s++) {
    for (let q = 0; q < numQubits; q++) {
      const g = grid[q][s];
      if (g === "H") lines.push("qc.h(" + q + ")");
      if (g === "X") lines.push("qc.x(" + q + ")");
      if (g === "Y") lines.push("qc.y(" + q + ")");
      if (g === "Z") lines.push("qc.z(" + q + ")");
      if (g === "RX") lines.push("qc.rx(1.5708, " + q + ")");
      if (g === "CX_CTRL") lines.push("qc.cx(" + q + ", " + (q + 1) + ")");
    }
  }
  document.getElementById("codeOut").textContent = lines.join(String.fromCharCode(10));
}

applyPreset();
