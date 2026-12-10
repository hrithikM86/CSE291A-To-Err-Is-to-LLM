from typing import List


def mean_absolute_deviation(numbers: List[float]) -> float:
    """Calculate the Mean Absolute Deviation around the mean.

    For an empty list, return 0.0.

    >>> mean_absolute_deviation([1.0, 2.0, 3.0, 4.0])
    1.0
    """
    if not numbers:
        return 0.0

    mean = sum(numbers) / len(numbers)
    total_diff = 0.0
    for number in numbers:
        total_diff += abs(number - mean)

    return total_diff / len(numbers)
