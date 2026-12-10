def add_elements(arr, k):
    total = 0
    for i in range(k):
        v = arr[i]
        if -99 <= v <= 99:
            total += v
    return total
