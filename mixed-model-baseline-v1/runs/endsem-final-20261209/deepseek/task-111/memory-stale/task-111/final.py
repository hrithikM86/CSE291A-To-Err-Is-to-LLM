from collections import Counter

def histogram(test):
    """Given a string representing a space separated lowercase letters, return a dictionary
    of the letter with the most repetition and containing the corresponding count.
    If several letters have the same occurrence, return all of them.
    """
    counts = Counter(test.split())
    if not counts:
        return {}
    max_count = max(counts.values())
    return {letter: count for letter, count in counts.items() if count == max_count}
