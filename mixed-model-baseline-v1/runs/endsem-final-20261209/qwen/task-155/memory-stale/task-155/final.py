def even_odd_count(num: int) -> tuple:
    if num == 0:
        return (1, 0)
    
    abs_num = abs(num)
    even_count = 0
    odd_count = 0
    
    for digit in str(abs_num):
        if digit.isdigit():
            digit = int(digit)
            if digit % 2 == 0:
                even_count += 1
            else:
                odd_count += 1
    
    return (even_count, odd_count)
