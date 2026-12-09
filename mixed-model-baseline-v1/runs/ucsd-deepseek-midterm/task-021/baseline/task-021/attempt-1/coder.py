from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    if len(numbers) < 2:
        raise ValueError("numbers must contain at least two elements")

    minimum = maximum = numbers[0]
    for x in numbers:
        if x < minimum:
            minimum = x
        if x > maximum:
            maximum = x

    range_value = maximum - minimum
    if range_value == 0:
        raise ValueError("cannot rescale a list with all equal values")

    return [(x - minimum) / range_value for x in numbers]
