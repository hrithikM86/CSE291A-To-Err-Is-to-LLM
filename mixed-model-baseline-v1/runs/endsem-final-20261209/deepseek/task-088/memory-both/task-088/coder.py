def sort_array(array):
    if not array:
        return []
    total = array[0] + array[-1]
    return sorted(array, reverse=(total % 2 == 0))
