def sorted_list_sum(lst):
    result = [s for s in lst if len(s) % 2 == 0]
    return sorted(result, key=lambda s: (len(s), s))
