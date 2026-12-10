def minSubArraySum(nums):
    """
    Given an array of integers nums, find the minimum sum of any non-empty sub-array
    of nums.
    Example
    minSubArraySum([2, 3, 4, 1, 2, 4]) == 1
    minSubArraySum([-1, -2, -3]) == -6
    """
    if not nums:
        raise ValueError("nums must contain at least one element")

    current_min = nums[0]
    best_min = nums[0]

    for x in nums[1:]:
        current_min = min(x, current_min + x)
        best_min = min(best_min, current_min)

    return best_min
