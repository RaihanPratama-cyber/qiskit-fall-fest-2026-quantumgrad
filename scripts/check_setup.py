"""Setup check (mirrors the starter repo's Bell-state example).

Builds a 2-qubit Bell state, runs it on the Aer simulator, and asserts
the two expected outcomes dominate the counts. Run this first:
    python scripts/check_setup.py
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import SamplerV2

qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()

sampler = SamplerV2(seed=42)
counts = sampler.run([(qc,)], shots=1024).result()[0].data.meas.get_counts()
print("Bell-state counts (1024 shots):", dict(sorted(counts.items())))

bell = counts.get("00", 0) + counts.get("11", 0)
assert bell >= 950, f"Bell states should dominate, got {bell}/1024"
print(f"OK: |00> + |11> = {bell}/1024 shots ({100 * bell / 1024:.1f}%). "
      "Qiskit + Aer are working.")
