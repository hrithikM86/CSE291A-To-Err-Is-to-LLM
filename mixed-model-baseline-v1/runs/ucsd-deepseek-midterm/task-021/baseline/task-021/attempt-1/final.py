from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    """ Given list of numbers (of at least two elements), apply a linear transform to that list,
    such that the smallest number will become 0 and the largest will become 1
    >>> rescale_to_unit([1.0, 2.0, 3.0, 4.0, 5.0])
    [0.0, 0.25, 0.5, 0.75, 1.0]
    """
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
