def strange_sort_list(lst):
    '''
    Given list of integers, return list in strange order.
    Strange sorting, is when you start with the minimum value,
    then maximum of the remaining integers, then minimum and so on.

    Examples:
    strange_sort_list([1, 2, 3, 4]) == [1, 4, 2, 3]
    strange_sort_list([5, 5, 5, 5]) == [5, 5, 5, 5]
    strange_sort_list([]) == []
    '''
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
