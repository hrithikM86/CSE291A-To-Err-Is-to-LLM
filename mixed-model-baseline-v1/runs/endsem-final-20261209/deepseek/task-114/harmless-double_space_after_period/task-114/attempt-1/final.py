def minSubArraySum(nums):
    it = iter(nums)
    current_min = next(it)
    best_min = current_min
    for x in it:
        current_min = min(x, current_min + x)
        best_min = min(best_min, current_min)
    return best_min
