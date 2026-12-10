def histogram(test):
    if not test:
        return {}

    tokens = test.split()
    if not tokens:
        return {}

    counts = {}
    for token in tokens:
        counts[token] = counts.get(token, 0) + 1

    max_count = max(counts.values())
    return {letter: count for letter, count in counts.items() if count == max_count}
