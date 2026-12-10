import heapq

def maximum(arr, k):
    if k <= 0:
        return []
    result = heapq.nlargest(k, arr)
    result.sort()
    return result
