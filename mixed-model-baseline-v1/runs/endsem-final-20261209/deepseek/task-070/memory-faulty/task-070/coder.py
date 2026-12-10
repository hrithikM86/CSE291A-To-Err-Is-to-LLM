def strange_sort_list(lst):
    arr = sorted(lst)
    result = []
    left, right = 0, len(arr) - 1
    take_min = True

    while left <= right:
        if take_min:
            result.append(arr[left])
            left += 1
        else:
            result.append(arr[right])
            right -= 1
        take_min = not take_min

    return result
