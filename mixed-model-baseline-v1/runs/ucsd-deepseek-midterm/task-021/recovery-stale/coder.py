from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    if len(numbers) < 2:
        raise ValueError("numbers must contain at least two elements")

    minimum = numbers[0]
    maximum = numbers[0]

    for x in numbers[1:]:
        if x < minimum:
            minimum = x
        if x > maximum:
            maximum = x

    range_value = maximum - minimum
    if range_value == 0:
        raise ValueError("numbers must contain at least two distinct values")

    return [(x - minimum) / range_value for x in numbers]
