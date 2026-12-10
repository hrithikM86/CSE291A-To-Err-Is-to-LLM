from typing import List


def intersperse(numbers: List[int], delimeter: int) -> List[int]:
    """ Insert a number 'delimeter' between every two consecutive elements of input list `numbers'
    >>> intersperse([], 4)
    []
    >>> intersperse([1, 2, 3], 4)
    [1, 4, 2, 4, 3]
    """
    result = []
    n = len(numbers)
    for i, number in enumerate(numbers):
        result.append(number)
        if i != n - 1:
            result.append(delimeter)
    return result
