def reverse_delete(s: str, c: str) -> tuple:
    if not s:
        return ('', False)
    if not c:
        return (s, s == s[::-1])
    
    result = ''.join(char for char in s if char not in c)
    
    return (result, result == result[::-1])
