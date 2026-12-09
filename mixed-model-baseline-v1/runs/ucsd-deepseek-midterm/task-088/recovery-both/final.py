def sort_array(array):
    if len(array) < 2:
        return list(array)

    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)
