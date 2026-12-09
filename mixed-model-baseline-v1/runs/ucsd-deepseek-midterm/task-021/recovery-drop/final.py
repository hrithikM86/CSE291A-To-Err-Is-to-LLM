from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    """Given a list of numbers (at least two elements), apply a linear transform
    so that the smallest number becomes 0 and the largest becomes 1.

    >>> rescale_to_unit([1.0, 2.0, 3.0, 4.0, 5.0])
    [0.0, 0.25, 0.5, 0.75, 1.0]
    """
    if len(numbers) < 2:
        raise ValueError("numbers must contain at least two elements")

    minimum = maximum = numbers[0]
    for value in numbers:
        if value < minimum:
            minimum = value
        if value > maximum:
            maximum = value

    range_value = maximum - minimum
    if range_value == 0:
        raise ValueError("cannot rescale a list with all equal values")

    return [(value - minimum) / range_value for value in numbers]
