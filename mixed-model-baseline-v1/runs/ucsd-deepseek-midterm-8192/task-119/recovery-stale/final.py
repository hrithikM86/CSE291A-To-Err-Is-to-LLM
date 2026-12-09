def match_parens(lst):
    def is_good(first, second):
        balance = 0
        for ch in first:
            if ch == '(':
                balance += 1
            elif ch == ')':
                balance -= 1
                if balance < 0:
                    return False
            else:
                return False
        for ch in second:
            if ch == '(':
                balance += 1
            elif ch == ')':
                balance -= 1
                if balance < 0:
                    return False
            else:
                return False
        return balance == 0

    if not isinstance(lst, list) or len(lst) != 2:
        return 'No'
    if not all(isinstance(s, str) for s in lst):
        return 'No'

    if is_good(lst[0], lst[1]) or is_good(lst[1], lst[0]):
        return 'Yes'
    return 'No'
