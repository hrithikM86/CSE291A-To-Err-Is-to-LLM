import re

def fruit_distribution(s, n):
    """
    Return the number of mango fruits in the basket.

    The string s describes the number of apples and oranges, for example
    "5 apples and 6 oranges". The integer n is the total number of fruits.
    """
    numbers = re.findall(r"\d+", s)
    apples = int(numbers[0])
    oranges = int(numbers[1])
    return n - apples - oranges
