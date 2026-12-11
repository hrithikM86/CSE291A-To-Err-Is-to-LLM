def next_smallest(lst):
    if not lst:
        return None
    unique_elements = set(lst)
    if len(unique_elements) < 2:
        return None
    sorted_lst = sorted(lst)
    second_smallest = None
    for num in sorted_lst:
        if num > sorted_lst[0]:
            second_smallest = num
            break
    return second_smallest
