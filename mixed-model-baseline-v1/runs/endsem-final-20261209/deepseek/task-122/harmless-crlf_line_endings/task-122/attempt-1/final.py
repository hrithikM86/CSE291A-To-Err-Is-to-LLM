def add_elements(arr, k):
    total = 0
    for i in range(k):
        x = arr[i]
        if -99 <= x <= 99:
            total += x
    return total
