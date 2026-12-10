def add_elements(arr, k):
    total = 0
    for i in range(k):
        x = arr[i]
        if abs(x) <= 99:
            total += x
    return total
