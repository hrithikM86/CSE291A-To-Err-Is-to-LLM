def fizz_buzz(n: int):
    count = 0
    for x in range(1, n):
        if x % 11 == 0 or x % 13 == 0:
            count += str(x).count('7')
    return count
