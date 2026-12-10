def minSubArraySum(nums):
    if not nums:
        raise ValueError("nums must be non-empty")
    min_ending_here = min_sum = nums[0]
    for x in nums[1:]:
        min_ending_here = min(x, min_ending_here + x)
        if min_ending_here < min_sum:
            min_sum = min_ending_here
    return min_sum
