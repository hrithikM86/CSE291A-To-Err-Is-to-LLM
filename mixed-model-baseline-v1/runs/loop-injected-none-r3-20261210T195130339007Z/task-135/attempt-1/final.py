def can_arrange(arr):
    if not arr or len(arr) == 1:
        return -1
    
    largest_index = -1
    for i in range(1, len(arr)):
        if arr[i] < arr[i-1]:
            largest_index = i
    
    return largest_index
