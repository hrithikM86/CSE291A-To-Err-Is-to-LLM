def reverse_delete(s, c):
    remove_set = set(c)
    filtered = ''.join(ch for ch in s if ch not in remove_set)
    return (filtered, filtered == filtered[::-1])
