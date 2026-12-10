def incr_list(l: list) -> list:
    if not isinstance(l, list):
        raise TypeError("Input must be a list")
    
    if not l:
        return []
    
    result = []
    for x in l:
        result.append(x + 1)
    
    return result
