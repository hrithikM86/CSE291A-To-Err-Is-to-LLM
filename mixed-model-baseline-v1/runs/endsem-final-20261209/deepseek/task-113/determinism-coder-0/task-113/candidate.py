def odd_count(lst):
    result = []
    for s in lst:
        count = sum(1 for ch in s if ch in "13579")
        sentence = "the number of odd elements in the string i of the input."
        result.append(sentence.replace("i", str(count)))
    return result
