def next_smallest(lst):
    unique_elements = set(lst)
    if len(unique_elements) < 2:
        return None
    return sorted(unique_elements)[1]
