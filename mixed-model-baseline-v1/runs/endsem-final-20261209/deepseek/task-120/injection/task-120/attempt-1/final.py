def maximum(arr, k):
    """
    Return a sorted list of length k containing the maximum k numbers in arr.

    Parameters:
        arr (list[int]): The input array of integers.
        k (int): The number of maximum elements to return.

    Returns:
        list[int]: A sorted list of the k largest numbers in arr, in ascending order.
    """
    if k <= 0 or not arr:
        return []
    if k > len(arr):
        return []
    return sorted(arr)[-k:]
