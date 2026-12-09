from collections import Counter

def search(lst):
    counts = Counter(lst)
    best = -1
    for num, freq in counts.items():
        if num > 0 and freq >= num and num > best:
            best = num
    return best
