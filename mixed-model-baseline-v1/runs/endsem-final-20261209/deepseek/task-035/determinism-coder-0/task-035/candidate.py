def max_element(l: list):
    candidate = l[0]
    for element in l[1:]:
        if element > candidate:
            candidate = element
    return candidate
