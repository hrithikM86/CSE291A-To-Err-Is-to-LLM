def strange_sort_list(lst):
    values = sorted(lst)
    result = []
    left, right = 0, len(values) - 1
    take_min = True

    while left <= right:
        if take_min:
            result.append(values[left])
            left += 1
        else:
            result.append(values[right])
            right -= 1
        take_min = not take_min

    return result
