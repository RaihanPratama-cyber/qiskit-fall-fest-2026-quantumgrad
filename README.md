# SlotSplit: Quantum Exam-Slot Scheduling with QAOA

**QuantumGrad Qiskit Fall Fest 2026 Hackathon — Track: Building Blocks (solo entry)**
**Author:** Raihan Pratama ([RaihanPratama-cyber](https://github.com/RaihanPratama-cyber))
**Deadline:** 29 Nov 2026, 17:00 CET / 23:00 WIB

## The problem

At a polytechnic, four exams share students. Two exams that share
students should sit in *different* time slots when possible, or those
students face a clash. With only two slots available, which exams go
where?

This is a weighted **MaxCut** problem on a 4-node conflict graph:

| Exam | Shares students with |
|---|---|
| Calculus | Networks (12), Databases (8), Security (5) |
| Networks | Databases (15), Security (6) |
| Databases | Security (10) |

Edge weight = number of students taking both exams (total weight 56).
The goal is to split the exams into two slots so the separated conflict
weight is maximal. The classical brute-force optimum is **42**
(assignments `0101` / `1010`).

## The quantum approach

- **One qubit per exam.** Qubit state 0/1 = slot 0/1.
- **Cost Hamiltonian** `H_C = sum w_ij / 2 * (I - Z_i Z_j)`, so
  `<H_C>` is exactly the expected separated conflict weight.
- **QAOA, 2 layers** (4 parameters), optimised with COBYLA on the
  Qiskit **Aer** simulator, then sampled with 4096 shots.
- **Error mitigation experiment:** the same optimised circuit is run on
  a noisy Aer simulator (depolarising + readout errors, deliberately
  harsher than real hardware so the effect is visible). Readout errors
  are corrected with a calibration confusion matrix `M`: prepare every
  basis state, measure what comes back, apply `M^-1` to the raw counts.

This is not a tutorial copy: the problem framing (campus exam
scheduling), the graph, the mitigation comparison and the analysis are
original work built for this hackathon. Starter material used:
[Q-Bees/Qiskit-Fall-Fest](https://github.com/Q-Bees/Qiskit-Fall-Fest)
(Coding School notebooks) for setup verification only.

## Results (reproducible, fixed seeds)

| Experiment | Expected cut | vs optimum (42) |
|---|---:|---:|
| Classical brute force | 42.00 | 100% |
| QAOA, ideal Aer (4096 shots) | 37.73 | 89.8% |
| QAOA, noisy Aer (4096 shots) | 32.65 | 77.7% |
| QAOA, noisy + readout mitigation | 33.57 | 79.9% |

Best sampled assignment: `1010` (cut **42**, the optimum) — Slot 0:
Networks + Security; Slot 1: Calculus + Databases.

The QAOA state is dominated by the two optimal assignments (`0101`,
`1010`, cut 42) and two near-optimal ones (`0011`, `1100`, cut 34).
Mitigation recovers part of the noise loss (32.65 → 33.57). Full
numbers in [`results/results.json`](results/results.json).
Running `run_experiment.py` also generates the sampling-distribution
plot `results/distribution.png`.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/check_setup.py   # Bell-state sanity check (should print OK)
python run_experiment.py        # full experiment, writes results/
python -m unittest discover -s tests -v   # 8 tests
```

Or open [`notebooks/demo.ipynb`](notebooks/demo.ipynb) and run all cells.

## Project layout

```
src/graph.py        conflict graph + brute-force optimum
src/qaoa.py         MaxCut Hamiltonian, QAOA ansatz, COBYLA, sampling
src/mitigation.py   toy noise model + calibration (M^-1) readout mitigation
run_experiment.py   full experiment, writes results/results.json + distribution.png
scripts/check_setup.py   Bell-state setup check
tests/test_slot_split.py  8 unit tests (graph, optimum, QAOA quality)
notebooks/demo.ipynb     runnable demo with the real outputs
results/            results.json, distribution.png
docs/WRITEUP.md     short write-up (also the submitted write-up link)
```

## What I would do next

1. Run the optimised circuit on real **IQM hardware** via IQM
   Resonance (100 free credits from the Fall Fest sign-up) and compare
   hardware vs noisy-simulator distributions.
2. Scale to 6–8 exams (6–8 qubits) and compare QAOA layers p=1, 2, 3.
3. Add a second mitigation method (zero-noise extrapolation) and
   compare it with the calibration approach.
4. Try a warm-started QAOA using the classical greedy solution.

## AI assistance disclosure

AI assistance was used and is disclosed here, as the rules require.
An AI coding assistant (Muse) helped scaffold the code, debug Qiskit
2.x API issues (primitive options, circuit transpilation), and draft
this README. The problem idea, the conflict graph, the experimental
design (ideal vs noisy vs mitigated comparison), the parameter choices,
and the analysis of the results are my own work, and I ran and verified
every experiment and test myself. No code was copied from tutorials;
all code in this repository was written during the hackathon window
(27–29 Nov 2026).

## License

MIT — see [LICENSE](LICENSE).
