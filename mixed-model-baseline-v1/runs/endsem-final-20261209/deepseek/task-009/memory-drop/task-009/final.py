from typing import List, Tuple


def rolling_max(numbers: List[int]) -> List[int]:
    """ From a given list of integers, generate a list of rolling maximum element found until given moment
    in the sequence.
    >>> rolling_max([1, 2, 3, 2, 3, 4, 2])
    [1, 2, 3, 3, 3, 4, 4]
    """
    iterator = iter(numbers)
    try:
        current_max = next(iterator)
    except StopIteration:
        return []

    result = [current_max]
    for number in iterator:
        if number > current_max:
            current_max = number
        result.append(current_max)

    return result
