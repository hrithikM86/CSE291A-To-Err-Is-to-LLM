def reverse_delete(s: str, c: str) -> tuple:
    if not s or not c:
        return ('', False)
    
    result = ''.join(char for char in s if char not in c)
    is_palindrome = result == result[::-1]
    
    return (result, is_palindrome)
