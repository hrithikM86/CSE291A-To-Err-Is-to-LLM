def can_arrange(arr):
    # Function body
    if not arr:
        return -1
    if len(arr) == 1:
        return -1
    
    for i in range(len(arr) - 2, -1, -1):
        if arr[i] < arr[i + 1]:
            return i
    
    return -1
