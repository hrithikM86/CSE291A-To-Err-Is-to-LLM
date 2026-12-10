def by_length(arr):
    names = [
        "",
        "One",
        "Two",
        "Three",
        "Four",
        "Five",
        "Six",
        "Seven",
        "Eight",
        "Nine",
    ]
    valid_digits = [
        x for x in arr
        if isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 9
    ]
    valid_digits.sort(reverse=True)
    return [names[digit] for digit in valid_digits]
