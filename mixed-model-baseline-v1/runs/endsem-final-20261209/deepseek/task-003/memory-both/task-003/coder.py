from typing import List


def below_zero(operations: List[int]) -> bool:
    """Return True if the account balance ever falls below zero."""
    balance = 0
    for operation in operations:
        balance += operation
        if balance < 0:
            return True
    return False
