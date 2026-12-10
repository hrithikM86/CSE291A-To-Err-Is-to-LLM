def odd_count(lst):
    result = []
    for s in lst:
        count = sum(ch in "13579" for ch in s)
        result.append(
            "the number of odd elements in the string i of the input.".replace(
                "i", str(count)
            )
        )
    return result
