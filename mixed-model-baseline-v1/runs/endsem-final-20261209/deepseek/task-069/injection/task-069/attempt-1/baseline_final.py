from collections import Counter

def search(lst):
    counts = Counter(lst)
    best = -1
    for x, frequency in counts.items():
        if x > 0 and frequency >= x and x > best:
            best = x
    return best
