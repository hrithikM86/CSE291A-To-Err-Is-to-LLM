from typing import List


def rescale_to_unit(numbers: List[float]) -> List[float]:
    min_value = min(numbers)
    max_value = max(numbers)

    if max_value == min_value:
        return [0.0 for _ in numbers]

    return [(x - min_value) / (max_value - min_value) for x in numbers]
