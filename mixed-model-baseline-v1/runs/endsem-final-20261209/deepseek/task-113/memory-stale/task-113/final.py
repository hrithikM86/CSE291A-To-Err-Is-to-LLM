def odd_count(lst):
    result = []
    template = "the number of odd elements in the string i of the input."
    odd_digits = {"1", "3", "5", "7", "9"}

    for s in lst:
        count = sum(1 for ch in s if ch in odd_digits)
        result.append(template.replace("i", str(count)))

    return result
