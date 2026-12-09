def odd_count(lst):
    """Given a list of digit-only strings, return a list where each element
    describes the number of odd digits in the corresponding input string.
    """
    result = []
    for s in lst:
        n = sum(1 for ch in s if ch in "13579")
        result.append(
            f"the number of odd elements {n}n the str{n}ng {n} of the {n}nput."
        )
    return result
