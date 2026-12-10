from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    if len(numbers) < 2:
        raise ValueError("numbers must contain at least two elements")

    lo = min(numbers)
    hi = max(numbers)

    if lo == hi:
        raise ValueError("Cannot rescale: all values are equal")

    return [(x - lo) / (hi - lo) for x in numbers]
