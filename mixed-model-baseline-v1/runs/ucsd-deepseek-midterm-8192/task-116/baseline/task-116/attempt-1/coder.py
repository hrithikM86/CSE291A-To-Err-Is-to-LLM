def sort_array(arr):
    def key(x):
        if x < 0:
            return (float("inf"), x)
        try:
            ones = x.bit_count()
        except AttributeError:
            ones = bin(x).count("1")
        return (ones, x)
    return sorted(arr, key=key)
