"""SlotSplit: exam-slot scheduling as a weighted MaxCut problem.

Four exams share students. Two exams that share students must not sit in
the same time slot if it can be avoided, so we split the exams into two
slots to maximise the number of *separated* shared-student conflicts.
That is exactly weighted MaxCut on the 4-node conflict graph below, which
we solve with QAOA (see qaoa.py) and check against the classical
brute-force optimum.

Exams (nodes):  0 = Calculus, 1 = Networks, 2 = Databases, 3 = Security
Edge weight    = number of students taking both exams.
"""

from __future__ import annotations

import itertools

EXAMS = ["Calculus", "Networks", "Databases", "Security"]

# (exam_i, exam_j, shared_students)
EDGES = [
    (0, 1, 12),
    (0, 2, 8),
    (0, 3, 5),
    (1, 2, 15),
    (1, 3, 6),
    (2, 3, 10),
]

N_QUBITS = len(EXAMS)
TOTAL_WEIGHT = sum(w for _, _, w in EDGES)  # 56


def cut_value(bitstring: str) -> int:
    """Cut weight of a slot assignment.

    bitstring[i] is the slot (0 or 1) of exam i. An edge counts when its
    two exams land in different slots.
    """
    total = 0
    for i, j, w in EDGES:
        if bitstring[i] != bitstring[j]:
            total += w
    return total


def brute_force_optimum() -> tuple[int, list[str]]:
    """Exhaustive classical optimum: (best cut value, best assignments)."""
    best = -1
    best_assignments: list[str] = []
    for bits in itertools.product("01", repeat=N_QUBITS):
        s = "".join(bits)
        value = cut_value(s)
        if value > best:
            best, best_assignments = value, [s]
        elif value == best:
            best_assignments.append(s)
    return best, best_assignments


def assignment_to_slots(bitstring: str) -> dict[int, list[str]]:
    """Pretty slot assignment: {slot: [exam names]}."""
    slots: dict[int, list[str]] = {0: [], 1: []}
    for i, bit in enumerate(bitstring):
        slots[int(bit)].append(EXAMS[i])
    return slots
