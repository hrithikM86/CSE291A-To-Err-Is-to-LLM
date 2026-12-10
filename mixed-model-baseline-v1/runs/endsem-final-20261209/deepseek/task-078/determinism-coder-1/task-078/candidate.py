def hex_key(num):
    return sum(ch in "2357BD" for ch in num)
