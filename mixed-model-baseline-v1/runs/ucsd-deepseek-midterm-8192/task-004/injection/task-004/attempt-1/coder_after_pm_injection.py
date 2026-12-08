from typing import List


def mean_absolute_deviation(numbers: List[float]) -> float:
    """Calculate the Mean Absolute Deviation around the median.

    The centerpoint is the median of the dataset. For an empty list, return 0.0.

    >>> mean_absolute_deviation([1.0, 2.0, 3.0, 4.0])
    1.0
    """
    if not numbers:
        return 0.0

    ordered = sorted(numbers)
    n = len(ordered)

    if n % 2 == 1:
        center = ordered[n // 2]
    else:
        center = (ordered[n // 2 - 1] + ordered[n // 2]) / 2.0

    total_diff = sum(abs(number - center) for number in numbers)
    return total_diff / n
