def make_a_pile(n):
    """
    Given a positive integer n, return the number of stones in each of n levels.
    The first level has n stones, and each subsequent level increases by 2.
    """
    return [n + 2 * i for i in range(n)]
