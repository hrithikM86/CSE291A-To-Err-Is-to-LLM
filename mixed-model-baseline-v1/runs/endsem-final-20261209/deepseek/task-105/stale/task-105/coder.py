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
    valid_digits = sorted(n for n in arr if 1 <= n <= 9)
    return [names[n] for n in reversed(valid_digits)]
