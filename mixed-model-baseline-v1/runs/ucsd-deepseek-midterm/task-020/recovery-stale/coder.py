from typing import List, Tuple


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    ordered = sorted(numbers)
    best_pair = (ordered[0], ordered[1])
    best_diff = ordered[1] - ordered[0]

    for i in range(1, len(ordered) - 1):
        diff = ordered[i + 1] - ordered[i]
        if diff < best_diff:
            best_diff = diff
            best_pair = (ordered[i], ordered[i + 1])

    return best_pair
