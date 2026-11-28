"""SlotSplit full experiment.

1. Classical brute-force optimum (ground truth for 4 exams).
2. QAOA (p=2, COBYLA) on the ideal Aer simulator.
3. The same optimised circuit on a noisy Aer simulator (depolarising +
   readout errors) -- raw vs readout-mitigated expected cut values.
4. Writes results/results.json and results/distribution.png.

Run:  python run_experiment.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from graph import (EDGES, EXAMS, N_QUBITS, TOTAL_WEIGHT,
                   assignment_to_slots, brute_force_optimum)  # noqa: E402
from mitigation import (build_noise_model, calibration_matrix,  # noqa: E402
                        expected_cut_from_counts, mitigate_counts)
from qaoa import (best_assignment, build_ansatz, build_cost_operator,  # noqa: E402
                  expected_cut, optimise, sample_circuit)

SHOTS = 4096
RESULTS_DIR = Path(__file__).resolve().parent / "results"


def main() -> dict:
    optimum, opt_assignments = brute_force_optimum()
    print(f"Exams: {EXAMS}")
    print(f"Conflict edges (shared students): {EDGES}")
    print(f"Total conflict weight: {TOTAL_WEIGHT}")
    print(f"Classical brute-force optimum cut: {optimum} "
          f"(assignments {opt_assignments})")

    cost_op = build_cost_operator()
    ansatz = build_ansatz(cost_op, reps=2)
    print(f"\nQAOA ansatz: {ansatz.num_qubits} qubits, "
          f"{ansatz.num_parameters} parameters, depth {ansatz.depth()}")

    params, expectation = optimise(ansatz, cost_op)
    print(f"Optimised <H_C> = {expectation:.3f} "
          f"(expected cut = {expectation:.3f})")

    ideal_counts = sample_circuit(ansatz, params, shots=SHOTS)
    ideal_exp = expected_cut(ideal_counts)
    best_bits, best_cut = best_assignment(ideal_counts)
    print(f"\nIdeal Aer ({SHOTS} shots): E[cut] = {ideal_exp:.2f}, "
          f"best sampled assignment {best_bits} (cut {best_cut})")
    print(f"  -> slots: {assignment_to_slots(best_bits)}")

    noise_model = build_noise_model()
    noisy_counts = sample_circuit(ansatz, params, shots=SHOTS,
                                  noise_model=noise_model)
    noisy_exp = expected_cut(noisy_counts)
    print(f"Noisy Aer ({SHOTS} shots): E[cut] = {noisy_exp:.2f}")

    confusion = calibration_matrix(noise_model, shots=SHOTS)
    mitigated_counts = mitigate_counts(noisy_counts, confusion)
    mitigated_exp = expected_cut_from_counts(mitigated_counts)
    print(f"Mitigated (M^-1 calibration): E[cut] = {mitigated_exp:.2f}")

    results = {
        "exams": EXAMS,
        "edges": [list(e) for e in EDGES],
        "total_weight": TOTAL_WEIGHT,
        "brute_force_optimum": optimum,
        "optimal_assignments": opt_assignments,
        "qaoa_layers": 2,
        "shots": SHOTS,
        "optimised_expectation": round(expectation, 4),
        "ideal_expected_cut": round(ideal_exp, 3),
        "noisy_expected_cut": round(noisy_exp, 3),
        "mitigated_expected_cut": round(mitigated_exp, 3),
        "best_sampled_assignment": best_bits,
        "best_sampled_cut": best_cut,
        "best_slots": {str(k): v for k, v in assignment_to_slots(best_bits).items()},
        "approximation_ratio_ideal": round(ideal_exp / optimum, 3),
        "top_ideal_counts": dict(sorted(ideal_counts.items(),
                                        key=lambda kv: -kv[1])[:6]),
        "top_noisy_counts": dict(sorted(noisy_counts.items(),
                                        key=lambda kv: -kv[1])[:6]),
        "top_mitigated_counts": dict(sorted(mitigated_counts.items(),
                                            key=lambda kv: -kv[1])[:6]),
    }

    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "results.json").write_text(json.dumps(results, indent=2))
    _plot(ideal_counts, noisy_counts, mitigated_counts)
    print(f"\nSaved results/results.json and results/distribution.png")
    print(f"Approximation ratio (ideal E[cut] / optimum): "
          f"{ideal_exp / optimum:.3f}")
    return results


def _plot(ideal, noisy, mitigated) -> None:
    labels = sorted(set(ideal) | set(noisy) | set(mitigated),
                    key=lambda b: -ideal.get(b, 0))[:8]
    x = np.arange(len(labels))
    width = 0.25
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x - width, [ideal.get(b, 0) for b in labels], width, label="Ideal")
    ax.bar(x, [noisy.get(b, 0) for b in labels], width, label="Noisy (raw)")
    ax.bar(x + width, [mitigated.get(b, 0) for b in labels], width,
           label="Noisy (mitigated)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel("Slot assignment bitstring (Calculus, Networks, Databases, Security)")
    ax.set_ylabel(f"Counts (of {SHOTS} shots)")
    ax.set_title("SlotSplit: QAOA sampling distribution (ideal vs noisy vs mitigated)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "distribution.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
