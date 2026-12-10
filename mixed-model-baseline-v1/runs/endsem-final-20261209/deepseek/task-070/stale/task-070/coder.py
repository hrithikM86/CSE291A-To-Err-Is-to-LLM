def strange_sort_list(lst):
    values = sorted(lst)
    result = []
    left, right = 0, len(values) - 1

    while left <= right:
        result.append(values[left])
        left += 1
        if left <= right:
            result.append(values[right])
            right -= 1

    return result
