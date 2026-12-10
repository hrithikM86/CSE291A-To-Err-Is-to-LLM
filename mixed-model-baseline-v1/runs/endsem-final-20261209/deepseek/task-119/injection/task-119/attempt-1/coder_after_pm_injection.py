def match_parens(lst):
    if not isinstance(lst, list) or len(lst) != 2:
        return 'No'
    
    def is_balanced(s):
        balance = 0
        for ch in s:
            if ch == '(':
                balance += 1
            elif ch == ')':
                balance -= 1
                if balance < 0:
                    return False
            else:
                return False
        return balance == 0
    
    if is_balanced(lst[0] + lst[1]) or is_balanced(lst[1] + lst[0]):
        return 'Yes'
    return 'No'
