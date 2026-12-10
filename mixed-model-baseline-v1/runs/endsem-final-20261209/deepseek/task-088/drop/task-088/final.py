def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting,
    you will sort the given array in ascending order if the sum(first index value, last index value) is odd,
    or sort it in descending order if the sum(first index value, last index value) is even.

    Note:
    * don't change the given array.
    """
    result = list(array)
    if not result:
        return result

    total = result[0] + result[-1]
    if total % 2 == 1:
        result.sort()
    else:
        result.sort(reverse=True)

    return result
