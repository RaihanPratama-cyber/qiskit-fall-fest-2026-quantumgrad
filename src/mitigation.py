"""Simple readout-error mitigation for the SlotSplit experiment.

Idea (textbook, no library magic): on a noisy device, measuring a
prepared basis state |z> sometimes returns a different bitstring z'.
We measure that confusion directly: prepare each of the 2^n basis
states, record what the noisy simulator returns, and build the
confusion matrix M with M[measured][prepared] = P(measured | prepared).
A raw count vector c_raw is then corrected with

    c_mitigated = M^{-1} c_raw   (least squares, clipped, renormalised)

and the expected cut value is recomputed from the mitigated counts.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error
from qiskit_aer.primitives import SamplerV2

from graph import N_QUBITS, cut_value


def build_noise_model(*, seed: int = 7) -> NoiseModel:
    """A deliberately harsh toy noise model (much worse than real IQM
    hardware) so the mitigation effect is visible on the simulator."""
    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(depolarizing_error(0.01, 1), ["rx", "ry", "rz", "h", "x"])
    noise.add_all_qubit_quantum_error(depolarizing_error(0.05, 2), ["cx", "rzz"])
    readout = ReadoutError([[0.97, 0.03], [0.05, 0.95]])
    noise.add_all_qubit_readout_error(readout)
    return noise



def _calibration_counts(noise_model: NoiseModel, *, shots: int = 4096) -> np.ndarray:
    """Confusion matrix M[measured][prepared] from basis-state runs."""
    n_states = 2 ** N_QUBITS
    matrix = np.zeros((n_states, n_states))
    sampler = SamplerV2(options={"backend_options": {
        "noise_model": noise_model, "seed_simulator": 7}})
    for prepared in range(n_states):
        qc = QuantumCircuit(N_QUBITS)
        for q in range(N_QUBITS):
            if (prepared >> q) & 1:
                qc.x(q)
        qc.measure_all()
        counts = sampler.run([(qc,)], shots=shots).result()[0].data.meas.get_counts()
        for measured_str, n in counts.items():
            matrix[int(measured_str, 2), prepared] = n / shots
    return matrix


def mitigate_counts(raw_counts: dict[str, int],
                    confusion: np.ndarray) -> dict[str, int]:
    """Apply M^{-1} to a raw count vector; returns integer-like counts."""
    n_states = 2 ** N_QUBITS
    raw = np.zeros(n_states)
    for bits, n in raw_counts.items():
        raw[int(bits, 2)] = n
    mitigated, *_ = np.linalg.lstsq(confusion, raw, rcond=None)
    mitigated = np.clip(mitigated, 0, None)
    total = mitigated.sum()
    if total > 0:
        mitigated = mitigated / total * raw.sum()
    return {format(i, f"0{N_QUBITS}b"): int(round(v))
            for i, v in enumerate(mitigated) if v >= 0.5}


def expected_cut_from_counts(counts: dict[str, int]) -> float:
    total = sum(counts.values())
    return sum(n * cut_value(bits) for bits, n in counts.items()) / total


def calibration_matrix(noise_model: NoiseModel, *, shots: int = 4096) -> np.ndarray:
    """Confusion matrix M[measured][prepared] from basis-state runs."""
    return _calibration_counts(noise_model, shots=shots)
