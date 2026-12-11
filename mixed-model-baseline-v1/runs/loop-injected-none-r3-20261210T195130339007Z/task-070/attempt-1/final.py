def strange_sort_list(lst: list) -> list:
    if not lst:
        return []
    
    sorted_lst = lst.copy()
    result = []
    
    while sorted_lst:
        min_val = min(sorted_lst)
        result.append(min_val)
        sorted_lst.remove(min_val)
        if sorted_lst:
            max_val = max(sorted_lst)
            result.append(max_val)
            sorted_lst.remove(max_val)
    
    return result
