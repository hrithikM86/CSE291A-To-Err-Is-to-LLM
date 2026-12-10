from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    """ Given list of numbers (of at least two elements), apply a linear transform to that list,
    such that the smallest number will become 0 and the largest will become 1
    >>> rescale_to_unit([1.0, 2.0, 3.0, 4.0, 5.0])
    [0.0, 0.25, 0.5, 0.75, 1.0]
    """
    if len(numbers) < 2:
        raise ValueError("Cannot rescale: at least two elements are required")

    lo = min(numbers)
    hi = max(numbers)

    if lo == hi:
        raise ValueError("Cannot rescale: all values are equal")

    return [(x - lo) / (hi - lo) for x in numbers]
