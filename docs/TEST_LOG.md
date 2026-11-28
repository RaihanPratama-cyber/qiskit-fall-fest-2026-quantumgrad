=== $ python scripts/check_setup.py ===
Bell-state counts (1024 shots): {'00': 521, '11': 503}
OK: |00> + |11> = 1024/1024 shots (100.0%). Qiskit + Aer are working.

=== $ python run_experiment.py ===
Exams: ['Calculus', 'Networks', 'Databases', 'Security']
Conflict edges (shared students): [(0, 1, 12), (0, 2, 8), (0, 3, 5), (1, 2, 15), (1, 3, 6), (2, 3, 10)]
Total conflict weight: 56
Classical brute-force optimum cut: 42 (assignments ['0101', '1010'])

QAOA ansatz: 4 qubits, 4 parameters, depth 12
Optimised <H_C> = 37.790 (expected cut = 37.790)

Ideal Aer (4096 shots): E[cut] = 37.73, best sampled assignment 1010 (cut 42)
  -> slots: {0: ['Networks', 'Security'], 1: ['Calculus', 'Databases']}
Noisy Aer (4096 shots): E[cut] = 32.65
Mitigated (M^-1 calibration): E[cut] = 33.57

Saved results/results.json and results/distribution.png
Approximation ratio (ideal E[cut] / optimum): 0.898

=== $ python -m unittest discover -s tests -v ===
test_assignment_to_slots (test_slot_split.TestGraph.test_assignment_to_slots) ... ok
test_brute_force_optimum (test_slot_split.TestGraph.test_brute_force_optimum) ... ok
test_cut_value_examples (test_slot_split.TestGraph.test_cut_value_examples) ... ok
test_total_weight (test_slot_split.TestGraph.test_total_weight) ... ok
test_ansatz_shape (test_slot_split.TestQaoa.test_ansatz_shape) ... ok
test_best_sampled_assignment_is_optimal (test_slot_split.TestQaoa.test_best_sampled_assignment_is_optimal) ... ok
test_optimised_expectation_beats_random (test_slot_split.TestQaoa.test_optimised_expectation_beats_random) ... ok
test_sampled_expected_cut_close_to_optimum (test_slot_split.TestQaoa.test_sampled_expected_cut_close_to_optimum) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.786s

OK
