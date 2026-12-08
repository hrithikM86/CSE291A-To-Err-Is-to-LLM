def fruit_distribution(s,n):
    """
    Return the number of mango fruits in a basket.

    The string s describes the number of apples and oranges, and n is the
    total number of fruits in the basket. The number of mangoes is calculated
    as n minus the number of apples and oranges.
    """
    numbers = []
    for token in s.split():
        if token.isdigit():
            numbers.append(int(token))
    return n - sum(numbers)
