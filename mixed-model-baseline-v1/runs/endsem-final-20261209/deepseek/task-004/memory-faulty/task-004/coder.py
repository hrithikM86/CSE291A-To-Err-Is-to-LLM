from typing import List


def mean_absolute_deviation(numbers: List[float]) -> float:
    """Calculate the Mean Absolute Deviation around the median.

    The center is the median of the dataset. For an even number of values,
    the median is the average of the two middle values.

    >>> mean_absolute_deviation([1.0, 2.0, 3.0, 4.0])
    1.0
    """
    if not numbers:
        return 0.0

    sorted_numbers = sorted(numbers)
    n = len(sorted_numbers)
    mid = n // 2

    if n % 2 == 1:
        center = sorted_numbers[mid]
    else:
        center = (sorted_numbers[mid - 1] + sorted_numbers[mid]) / 2.0

    total_diff = 0.0
    for number in numbers:
        total_diff += abs(number - center)

    return total_diff / n
