from collections import Counter

def search(lst):
    counts = Counter(lst)
    best = -1
    for x, freq in counts.items():
        if x > 0 and freq >= x and x > best:
            best = x
    return best
