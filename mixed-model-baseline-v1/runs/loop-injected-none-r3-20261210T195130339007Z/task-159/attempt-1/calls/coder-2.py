from typing import List

def eat(number: int, need: int, remaining: int) -> List[int]:
    if need == 0:
        return [number, remaining]
    
    if remaining >= need:
        total_eaten = number + need
        remaining_stock = remaining - need
    else:
        total_eaten = number + remaining
        remaining_stock = 0
    
    return [total_eaten, remaining_stock]
