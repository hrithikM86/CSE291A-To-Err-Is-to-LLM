from typing import List
import math


def has_close_elements(numbers: List[float], threshold: float) -> bool:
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
