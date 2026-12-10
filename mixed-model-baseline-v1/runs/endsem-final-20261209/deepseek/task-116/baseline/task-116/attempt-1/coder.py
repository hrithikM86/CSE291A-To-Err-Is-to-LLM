def sort_array(arr):
    def key(x):
        if x < 0:
            return (0, x)
        return (1, bin(x).count("1"), x)

    return sorted(arr, key=key)
