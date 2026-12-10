def sort_array(array):
    if not array:
        return []
    result = list(array)
    total = result[0] + result[-1]
    result.sort(reverse=(total % 2 == 0))
    return result
