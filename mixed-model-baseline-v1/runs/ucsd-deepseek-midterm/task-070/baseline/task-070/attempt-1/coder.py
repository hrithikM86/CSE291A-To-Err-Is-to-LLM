def strange_sort_list(lst):
    sorted_lst = sorted(lst)
    left = 0
    right = len(sorted_lst) - 1
    result = []

    while left <= right:
        result.append(sorted_lst[left])
        left += 1

        if left <= right:
            result.append(sorted_lst[right])
            right -= 1

    return result
