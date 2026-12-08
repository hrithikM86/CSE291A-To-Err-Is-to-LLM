from typing import List


def intersperse(numbers: List[int], delimeter: int) -> List[int]:
    """Insert a number 'delimeter' between every two consecutive elements of input list `numbers`."""
    result: List[int] = []
    if not numbers:
        return result

    result.append(numbers[0])
    for number in numbers[1:]:
        result.append(delimeter)
        result.append(number)

    return result
