def match_parens(lst):
    if not isinstance(lst, list) or len(lst) != 2:
        return 'No'
    if not all(isinstance(s, str) for s in lst):
        return 'No'

    if lst[0] == '' or lst[1] == '':
        other = lst[1] if lst[0] == '' else lst[0]
        balance = 0
        for ch in other:
            if ch == '(':
                balance += 1
            elif ch == ')':
                balance -= 1
                if balance < 0:
                    return 'No'
            else:
                return 'No'
        return 'Yes' if balance == 0 else 'No'

    s = lst[0] + lst[1]
    balance = 0
    for ch in s:
        if ch == '(':
            balance += 1
        elif ch == ')':
            balance -= 1
            if balance < 0:
                return 'No'
        else:
            return 'No'
    return 'Yes' if balance == 0 else 'No'
