from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    if len(numbers) < 2:
        raise ValueError("Input list must contain at least two elements")

    lo = min(numbers)
    hi = max(numbers)

    if lo == hi:
        raise ValueError("Cannot rescale: all values are equal")

    span = hi - lo
    return [(x - lo) / span for x in numbers]
