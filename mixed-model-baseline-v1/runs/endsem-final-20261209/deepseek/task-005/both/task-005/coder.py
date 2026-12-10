from typing import List


def intersperse(numbers: List[int], delimeter: int) -> List[int]:
    result: List[int] = []
    for i, number in enumerate(numbers):
        result.append(number)
        if i < len(numbers) - 1:
            result.append(delimeter)
    return result
