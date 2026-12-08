def match_parens(lst):
    def is_good(first, second):
        balance = 0
        for ch in first:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                return False
        for ch in second:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                return False
        return balance == 0

    if is_good(lst[0], lst[1]):
        return 'Yes'
    if is_good(lst[1], lst[0]):
        return 'Yes'
    return 'No'
