from typing import List


def below_zero(operations: List[int]) -> bool:
    """Return True if the account balance falls below zero at any point."""
    balance = 0
    for operation in operations:
        balance += operation
        if balance < 0:
            return True
    return False
