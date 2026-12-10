def odd_count(lst):
    result = []
    template = "the number of odd elements in the string i of the input."
    for s in lst:
        count = sum(1 for ch in s if ch in "13579")
        result.append(template.replace("i", str(count)))
    return result
