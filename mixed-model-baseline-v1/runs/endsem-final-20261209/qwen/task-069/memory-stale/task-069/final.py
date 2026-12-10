def search(lst):
    from collections import Counter
    
    freq_dict = Counter(lst)
    max_val = -1
    
    for num, freq in freq_dict.items():
        if freq >= num > max_val:
            max_val = num
    
    return max_val
