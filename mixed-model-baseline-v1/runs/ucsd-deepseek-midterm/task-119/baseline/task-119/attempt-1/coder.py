def match_parens(lst):
    def stats(s):
        balance = 0
        min_prefix = 0
        for ch in s:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < min_prefix:
                min_prefix = balance
        return balance, min_prefix

    a, b = lst
    total_a, min_a = stats(a)
    total_b, min_b = stats(b)

    if min_a >= 0 and total_a + min_b >= 0 and total_a + total_b == 0:
        return 'Yes'

    if min_b >= 0 and total_b + min_a >= 0 and total_b + total_a == 0:
        return 'Yes'

    return 'No'
