import hqpe

ent = hqpe.install("entanglement", version=0.21)
reg = ent.create_bell_pair(qubits=3, backend="cudaq")
reg.inspect(shots=1000)
