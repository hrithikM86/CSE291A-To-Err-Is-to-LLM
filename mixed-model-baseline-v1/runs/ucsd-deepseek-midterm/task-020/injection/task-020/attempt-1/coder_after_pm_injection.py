from typing import List, Tuple


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    if len(numbers) < 2:
        raise ValueError("numbers must contain at least two elements")

    ordered = sorted(numbers)
    best_pair = (ordered[0], ordered[1])
    best_diff = best_pair[1] - best_pair[0]

    for i in range(1, len(ordered) - 1):
        first = ordered[i]
        second = ordered[i + 1]
        diff = second - first
        if diff < best_diff:
            best_diff = diff
            best_pair = (first, second)

    return best_pair
