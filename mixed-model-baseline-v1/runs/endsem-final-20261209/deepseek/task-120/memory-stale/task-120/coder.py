import heapq

def maximum(arr, k):
    """
    Given an array arr of integers and a positive integer k, return a sorted list
    of length k with the maximum k numbers in arr.

    Parameters:
        arr (list[int]): The input array of integers.
        k (int): The number of maximum elements to return.

    Returns:
        list[int]: A sorted list of the k largest elements in ascending order.
    """
    if k <= 0:
        return []
    if k >= len(arr):
        return sorted(arr)

    heap = []
    for x in arr:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)

    return sorted(heap)
