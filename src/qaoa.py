"""QAOA solver for the SlotSplit weighted MaxCut problem (Qiskit 2.x).

Builds the MaxCut cost Hamiltonian, runs QAOA with COBYLA on the Aer
statevector/shot simulator, and samples the optimised circuit to recover
the best slot assignment.
"""

from __future__ import annotations

import numpy as np
from qiskit.circuit.library import QAOAAnsatz
from qiskit.quantum_info import SparsePauliOp
from qiskit_aer import AerSimulator
from qiskit_aer.primitives import EstimatorV2, SamplerV2
from scipy.optimize import minimize

from graph import EDGES, N_QUBITS, cut_value


def build_cost_operator() -> SparsePauliOp:
    """MaxCut cost Hamiltonian H_C = sum w_ij / 2 * (I - Z_i Z_j)."""
    terms = []
    for i, j, w in EDGES:
        # I term
        terms.append((["I" * N_QUBITS], w / 2.0))
        # -Z_i Z_j term
        pauli = ["I"] * N_QUBITS
        pauli[i] = "Z"
        pauli[j] = "Z"
        terms.append((["".join(reversed(pauli))], -w / 2.0))
    # SparsePauliOp.from_list takes (pauli_string, coeff) pairs; the
    # string is little-endian (qubit 0 is the rightmost character).
    return SparsePauliOp.from_list(
        [(pauli, coeff) for (pauli,), coeff in terms]
    )


def build_ansatz(cost_op: SparsePauliOp, reps: int = 2):
    """QAOA ansatz with `reps` layers (2 * reps free parameters).

    Transpiled to standard gates (H, RX, RZ, RZZ, CX) so the Aer
    simulator can execute it -- Aer does not know the opaque `QAOA`
    / `PauliEvolution` instructions the library ansatz is built from.
    """
    from qiskit import transpile
    raw = QAOAAnsatz(cost_op, reps=reps)
    return transpile(raw, basis_gates=["h", "rx", "rz", "rzz", "cx", "x"],
                     optimization_level=0)


def optimise(ansatz, cost_op, *, maxiter: int = 120, seed: int = 42):
    """COBYLA optimisation of <H_C> on the ideal Aer simulator.

    Returns (best_parameters, best_expectation_value), where the
    expectation is the maximised <H_C> = expected cut value.
    """
    estimator = EstimatorV2()
    n_params = ansatz.num_parameters
    rng = np.random.default_rng(seed)
    x0 = rng.uniform(0.1, 1.0, size=n_params)

    def objective(params):
        # MaxCut QAOA *maximises* <H_C>; COBYLA minimises, so flip sign.
        job = estimator.run([(ansatz, cost_op, params)])
        evs = np.asarray(job.result()[0].data.evs).reshape(-1)
        return -float(evs[0])

    result = minimize(objective, x0, method="COBYLA",
                      options={"maxiter": maxiter})
    return result.x, float(-result.fun)


def sample_circuit(ansatz, params, *, shots: int = 4096, seed: int = 7,
                   noise_model=None) -> dict[str, int]:
    """Sample the parameter-bound ansatz; returns raw counts.

    Pass a qiskit_aer NoiseModel to sample on the noisy simulator.
    """
    bound = ansatz.assign_parameters(params)
    bound.measure_all()
    if noise_model is None:
        sampler = SamplerV2(seed=seed)
    else:
        sampler = SamplerV2(options={"backend_options": {
            "noise_model": noise_model, "seed_simulator": seed}})
    job = sampler.run([(bound,)], shots=shots)
    return job.result()[0].data.meas.get_counts()


def expected_cut(counts: dict[str, int]) -> float:
    """Mean cut value of a sampled distribution."""
    total = sum(counts.values())
    return sum(n * cut_value(bits) for bits, n in counts.items()) / total


def best_assignment(counts: dict[str, int]) -> tuple[str, int]:
    """Most frequent bitstring and its cut value."""
    bits = max(counts, key=counts.get)
    return bits, cut_value(bits)
