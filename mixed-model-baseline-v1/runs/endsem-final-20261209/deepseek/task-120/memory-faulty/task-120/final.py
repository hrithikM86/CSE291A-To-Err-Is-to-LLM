def maximum(arr, k):
    """
    Return a sorted list of length k containing the maximum k numbers in arr.

    Parameters:
        arr (list[int]): The input array of integers.
        k (int): The number of maximum elements to return.

    Returns:
        list[int]: A sorted list of the k largest elements in ascending order.
    """
    if not arr or k <= 0 or k > len(arr):
        return []
    if k == len(arr):
        return sorted(arr)
    return sorted(arr)[-k:]
