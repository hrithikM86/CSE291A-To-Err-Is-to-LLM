from typing import List

def eat(number: int, need: int, remaining: int) -> List[int]:
    total_eaten = number
    if remaining == 0:
        total_eaten += need
        remaining = 0
    elif need > remaining:
        total_eaten += remaining
        remaining = 0
    else:
        total_eaten += need
        remaining -= need
    return [total_eaten, remaining]
