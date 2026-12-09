from collections import Counter

def search(lst):
    counts = Counter(lst)
    best = -1
    for value, frequency in counts.items():
        if value > 0 and frequency >= value:
            best = max(best, value)
    return best
