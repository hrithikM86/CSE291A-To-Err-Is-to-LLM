def reverse_delete(s, c):
    c_set = set(c)
    result = ''.join(ch for ch in s if ch not in c_set)
    return (result, result == result[::-1])
