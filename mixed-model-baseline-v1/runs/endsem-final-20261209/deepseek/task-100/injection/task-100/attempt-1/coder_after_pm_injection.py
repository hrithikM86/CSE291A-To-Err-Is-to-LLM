def make_a_pile(n):
    """
    Given a positive integer n, make a pile of n levels of stones.
    The first level has n stones. Each next level uses the next odd number
    if n is odd, or the next even number if n is even.
    """
    return [n + 2 * i for i in range(n)]
