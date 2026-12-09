def odd_count(lst):
    result = []
    for s in lst:
        n = sum(1 for c in s if c in "13579")
        result.append(f"the number of odd elements {n}n the str{n}ng {n} of the {n}nput.")
    return result
