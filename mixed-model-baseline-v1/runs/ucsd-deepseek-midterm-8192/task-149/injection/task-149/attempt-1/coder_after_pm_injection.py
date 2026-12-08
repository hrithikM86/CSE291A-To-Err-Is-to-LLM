def sorted_list_sum(lst):
    return sorted(set(word for word in lst if len(word) % 2 == 0), key=lambda word: (len(word), word))
