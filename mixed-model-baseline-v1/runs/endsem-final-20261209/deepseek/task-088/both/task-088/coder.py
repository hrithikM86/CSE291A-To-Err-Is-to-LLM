def sort_array(array):
    result = list(array)
    if not result:
        return result

    total = result[0] + result[-1]
    result.sort(reverse=(total % 2 == 0))
    return result
