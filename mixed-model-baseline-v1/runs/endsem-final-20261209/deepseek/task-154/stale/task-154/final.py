def cycpattern_check(a , b):
    """You are given 2 words. You need to return True if the second word or any of its rotations is a substring in the first word
    cycpattern_check("abcd","abd") => False
    cycpattern_check("hello","ell") => True
    cycpattern_check("whassup","psus") => False
    cycpattern_check("abab","baa") => True
    cycpattern_check("efef","eeff") => False
    cycpattern_check("himenss","simen") => True

    """
    m = len(a)
    n = len(b)

    if n == 0:
        return True
    if n > m:
        return False

    doubled = b + b

    for i in range(m - n + 1):
        candidate = a[i:i + n]
        if candidate in doubled:
            return True

    return False
