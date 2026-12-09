def order_by_points(nums):
    def digit_sum(value):
        if value < 0:
            digits = str(-value)
            return -int(digits[0]) + sum(int(d) for d in digits[1:])
        return sum(int(d) for d in str(value))

    indexed = list(enumerate(nums))
    indexed.sort(key=lambda item: (digit_sum(item[1]), item[0]))
    return [value for _, value in indexed]
