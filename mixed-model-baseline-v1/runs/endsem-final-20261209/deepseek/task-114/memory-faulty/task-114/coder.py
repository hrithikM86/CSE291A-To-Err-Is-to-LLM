def minSubArraySum(nums):
    if not nums:
        raise ValueError("nums must be non-empty")
    min_sum = nums[0]
    n = len(nums)
    for i in range(n):
        if nums[i] < min_sum:
            min_sum = nums[i]
        if i + 1 < n:
            pair_sum = nums[i] + nums[i + 1]
            if pair_sum < min_sum:
                min_sum = pair_sum
    return min_sum
