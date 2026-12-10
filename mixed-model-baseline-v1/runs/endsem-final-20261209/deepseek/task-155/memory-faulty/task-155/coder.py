def even_odd_count(num):
    """Given an integer. return a tuple that has the number of even and odd digits respectively.

     Example:
        even_odd_count(-12) ==> (1, 1)
        even_odd_count(123) ==> (1, 2)
    """
    if num == 0:
        return (1, 0)

    digits = set(str(abs(num)))
    even_count = sum(1 for digit in digits if int(digit) % 2 == 0)
    odd_count = sum(1 for digit in digits if int(digit) % 2 == 1)
    return (even_count, odd_count)
