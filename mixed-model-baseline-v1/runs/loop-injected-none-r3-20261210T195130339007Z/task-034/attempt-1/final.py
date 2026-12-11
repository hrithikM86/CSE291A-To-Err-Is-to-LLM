def unique(l: list) -> list:
    if not l:
        return []
    
    unique_elements = set(l)
    sorted_unique_elements = sorted(unique_elements, reverse=False)
    
    return sorted_unique_elements
