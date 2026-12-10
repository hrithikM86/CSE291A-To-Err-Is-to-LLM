from collections import Counter

def search(lst):
    frequencies = Counter(lst)
    result = -1

    for value, frequency in frequencies.items():
        if value > 0 and frequency >= value and value > result:
            result = value

    return result
