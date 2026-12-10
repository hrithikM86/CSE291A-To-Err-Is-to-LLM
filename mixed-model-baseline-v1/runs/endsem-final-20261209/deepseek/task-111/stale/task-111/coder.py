def histogram(test):
    letters = test.split()
    if not letters:
        return {}

    counts = {}
    for letter in letters:
        counts[letter] = counts.get(letter, 0) + 1

    max_count = max(counts.values())
    return {letter: count for letter, count in counts.items() if count == max_count}
