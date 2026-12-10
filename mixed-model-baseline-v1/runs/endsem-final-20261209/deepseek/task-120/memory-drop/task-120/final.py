import heapq

def maximum(arr, k):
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
