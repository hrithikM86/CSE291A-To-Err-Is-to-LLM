import re

def fruit_distribution(s,n):
    """
    Return the number of mango fruits in a basket.

    The string s describes the number of apples and oranges, and n is the
    total number of fruits in the basket. The number of mangoes is calculated
    as n minus the number of apples and oranges.
    """
    numbers = re.findall(r"\d+", s)
    apples = int(numbers[0])
    oranges = int(numbers[1])
    return n - apples - oranges
