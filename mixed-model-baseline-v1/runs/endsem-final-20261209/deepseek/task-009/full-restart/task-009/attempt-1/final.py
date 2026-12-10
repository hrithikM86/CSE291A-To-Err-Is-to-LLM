from typing import List, Tuple


def rolling_max(numbers: List[int]) -> List[int]:
    """ From a given list of integers, generate a list of rolling maximum element found until given moment
    in the sequence.
    >>> rolling_max([1, 2, 3, 2, 3, 4, 2])
    [1, 2, 3, 3, 3, 4, 4]
    """
    if not numbers:
        return []

    result = []
    running_max = numbers[0]
    result.append(running_max)

    for number in numbers[1:]:
        if number > running_max:
            running_max = number
        result.append(running_max)

    return result
