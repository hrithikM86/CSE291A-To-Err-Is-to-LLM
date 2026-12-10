def incr_list(l: list) -> list:
    if not isinstance(l, list):
        raise TypeError("Input must be a list")
    
    result = [x + 1 for x in l]
    
    return result
