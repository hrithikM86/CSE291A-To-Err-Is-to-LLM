from typing import List
from collections import Counter


def remove_duplicates(numbers: List[int]) -> List[int]:
    counts = Counter(numbers)
    return [number for number in numbers if counts[number] == 1]
