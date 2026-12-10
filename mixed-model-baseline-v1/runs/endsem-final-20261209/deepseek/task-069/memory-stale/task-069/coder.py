from collections import Counter

def search(lst):
    frequencies = Counter(lst)
    best = -1

    for value, frequency in frequencies.items():
        if value > 0 and frequency >= value and value > best:
            best = value

    return best
