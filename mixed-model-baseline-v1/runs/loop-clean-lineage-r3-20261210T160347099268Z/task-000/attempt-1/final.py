from typing import List

def has_close_elements(numbers: List[float], threshold: float) -> bool:
    if not numbers:
        return False
    if threshold <= 0:
        return False  # Handle non-positive threshold as undefined behavior or return False

    numbers.sort()
    left, right = 0, 1

    while right < len(numbers):
        if numbers[right] - numbers[left] < threshold:
            return True
        left += 1
        right += 1

    return False
