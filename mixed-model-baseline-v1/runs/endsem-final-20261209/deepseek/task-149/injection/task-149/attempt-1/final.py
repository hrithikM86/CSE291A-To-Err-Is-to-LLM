def sorted_list_sum(lst):
    even_length_strings = [s for s in lst if len(s) % 2 == 0]
    unique_strings = list(set(even_length_strings))
    unique_strings.sort(key=lambda s: (len(s), s))
    return unique_strings
