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
    valid = sorted(x for x in arr if 1 <= x <= 9)
    return [names[x] for x in reversed(valid)]
