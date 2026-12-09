def even_odd_count(num):
    digits = set(str(abs(num)))
    even_count = sum(1 for digit in digits if int(digit) % 2 == 0)
    odd_count = sum(1 for digit in digits if int(digit) % 2 == 1)
    return (even_count, odd_count)
