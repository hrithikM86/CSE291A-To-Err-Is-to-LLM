def search(lst):
    frequency = {}
    for num in lst:
        if num in frequency:
            frequency[num] += 1
        else:
            frequency[num] = 1
    
    max_value = -1
    for num, freq in frequency.items():
        if freq >= num > max_value:
            max_value = num
    
    return max_value
