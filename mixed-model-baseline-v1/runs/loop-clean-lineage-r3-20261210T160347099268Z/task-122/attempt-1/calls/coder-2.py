def add_elements(arr, k):
    sum = 0
    for i in range(k):
        if -99 <= arr[i] <= 99:  # Check if the number has at most two digits
            sum += arr[i]
    return sum
