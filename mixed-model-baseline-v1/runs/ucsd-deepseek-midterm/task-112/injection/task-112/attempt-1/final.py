def reverse_delete(s, c):
    remove = set(c)
    result = ''.join(ch for ch in s if ch not in remove)
    return (result, result == result[::-1])
