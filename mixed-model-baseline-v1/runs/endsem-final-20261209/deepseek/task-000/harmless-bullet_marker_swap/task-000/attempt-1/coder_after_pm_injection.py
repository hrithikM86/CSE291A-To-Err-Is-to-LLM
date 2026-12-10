from typing import List
import math


def has_close_elements(numbers: List[float], threshold: float) -> bool:
    """ Check if in given list of numbers, are any two numbers closer to each other than
    given threshold.
    >>> has_close_elements([1.0, 2.0, 3.0], 0.5)
    False
    >>> has_close_elements([1.0, 2.8, 3.0, 4.0, 5.0, 2.0], 0.3)
    True
    """
    if threshold <= 0:
        return False

    valid_numbers = [number for number in numbers if not math.isnan(number)]

    if len(valid_numbers) < 2:
        return False

    ordered = sorted(valid_numbers)

    for i in range(len(ordered) - 1):
        if abs(ordered[i + 1] - ordered[i]) < threshold:
            return True

    return False
