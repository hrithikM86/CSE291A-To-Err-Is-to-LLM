def histogram(test):
    tokens = test.split()
    counts = {}
    for token in tokens:
        counts[token] = counts.get(token, 0) + 1

    if not counts:
        return {}

    max_count = max(counts.values())
    return {letter: count for letter, count in counts.items() if count == max_count}
