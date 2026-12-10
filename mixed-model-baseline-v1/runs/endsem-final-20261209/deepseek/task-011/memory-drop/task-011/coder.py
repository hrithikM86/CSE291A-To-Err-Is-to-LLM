def string_xor(a: str, b: str) -> str:
    n = len(a)
    result = []
    for i in range(n):
        if a[i] != b[i]:
            result.append('1')
        else:
            result.append('0')
    return ''.join(result)
