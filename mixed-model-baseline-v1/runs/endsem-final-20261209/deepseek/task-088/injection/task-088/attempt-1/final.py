def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting.
    Sort ascending if the sum of the first and last values is odd, otherwise sort descending.
    The original array is not modified.
    """
    if not array:
        return []

    first_last_sum = array[0] + array[-1]
    reverse = first_last_sum % 2 == 0
    return sorted(array, reverse=reverse)
