def match_parens(lst: list) -> str:
    if len(lst) != 2:
        return 'No'
    
    str1, str2 = lst
    
    def is_balanced(s: str) -> bool:
        balance = 0
        for char in s:
            if char == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                return False
        return balance == 0
    
    if is_balanced(str1) or is_balanced(str2):
        return 'Yes'
    
    if is_balanced(str1 + str2) or is_balanced(str2 + str1):
        return 'Yes'
    
    return 'No'
