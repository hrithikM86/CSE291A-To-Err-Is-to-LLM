def minSubArraySum(nums):
    if not nums:
        raise ValueError("nums must be non-empty")

    current_min = nums[0]
    best_min = nums[0]

    for x in nums[1:]:
        current_min = min(x, current_min + x)
        best_min = min(best_min, current_min)

    return best_min
