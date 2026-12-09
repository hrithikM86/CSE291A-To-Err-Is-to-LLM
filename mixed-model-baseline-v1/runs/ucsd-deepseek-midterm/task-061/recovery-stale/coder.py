def correct_bracketing(brackets: str):
    balance = 0
    for c in brackets:
        if c == '(':
            balance += 1
        elif c == ')':
            balance -= 1
            if balance < 0:
                return False
    return balance == 0
