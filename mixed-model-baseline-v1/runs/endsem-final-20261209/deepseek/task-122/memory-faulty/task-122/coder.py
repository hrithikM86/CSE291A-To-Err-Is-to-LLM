def add_elements(arr, k):
    total = 0
    for value in arr[:k]:
        if abs(value) <= 99:
            total += value
    return total
