def sort_array(array):
    result = list(array)
    if not result:
        return result

    total = result[0] + result[-1]
    if total % 2 == 1:
        result.sort()
    else:
        result.sort(reverse=True)

    return result
