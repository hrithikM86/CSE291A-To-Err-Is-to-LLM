def by_length(arr):
    names = {
        1: "One",
        2: "Two",
        3: "Three",
        4: "Four",
        5: "Five",
        6: "Six",
        7: "Seven",
        8: "Eight",
        9: "Nine",
    }
    valid_digits = [
        x for x in arr
        if isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 9
    ]
    valid_digits.sort(reverse=True)
    return [names[digit] for digit in valid_digits]
