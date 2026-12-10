def strange_sort_list(lst):
    sorted_vals = sorted(lst)
    result = []
    left = 0
    right = len(sorted_vals) - 1

    while left <= right:
        result.append(sorted_vals[left])
        left += 1

        if left <= right:
            result.append(sorted_vals[right])
            right -= 1

    return result
