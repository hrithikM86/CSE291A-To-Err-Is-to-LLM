def add_elements(arr, k):
    total = 0
    for i in range(k):
        value = arr[i]
        if abs(value) <= 99:
            total += value
    return total
