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
