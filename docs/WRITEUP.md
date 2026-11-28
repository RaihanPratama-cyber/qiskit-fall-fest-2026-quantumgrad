# SlotSplit — Short Write-up

**QuantumGrad Qiskit Fall Fest 2026 Hackathon, Building Blocks track (solo)**
**Raihan Pratama** — repo:
<https://github.com/RaihanPratama-cyber/qiskit-fall-fest-2026-quantumgrad>

## Problem

Four campus exams share students. With two exam slots, put exams that
share students in different slots whenever possible. Modelled as
weighted MaxCut on a 4-node conflict graph (edge weight = shared
students, total 56). Classical brute-force optimum: cut **42**.

## Method

QAOA with 2 layers (4 qubits, 4 parameters), cost Hamiltonian
`H_C = sum w_ij/2 (I - Z_i Z_j)`, optimised with COBYLA and sampled
(4096 shots) on the Qiskit Aer simulator. A second experiment runs the
same circuit on a noisy Aer simulator and corrects readout errors with
a calibration confusion matrix (`M^-1`).

## Results

- Ideal simulator: expected cut **37.73** (89.8% of optimum); best
  sampled assignment `1010` reaches the optimum cut of 42
  (Slot 0: Networks, Security; Slot 1: Calculus, Databases).
- Noisy simulator: expected cut drops to **32.65**; readout mitigation
  recovers part of it (**33.57**).
- 8 unit tests pass; the demo notebook reproduces every number above.

## Next step

Run the same circuit on real IQM hardware with the 100 free Fall Fest
Resonance credits and compare hardware results with the noisy
simulation.

## AI disclosure

An AI coding assistant helped scaffold and debug the code and draft
documentation. The problem, graph, experimental design and analysis
are my own; all code was written during the hackathon window.
