from collections import Counter

def search(lst):
    counts = Counter(lst)
    best = -1
    for value, count in counts.items():
        if value > 0 and count >= value and value > best:
            best = value
    return best
