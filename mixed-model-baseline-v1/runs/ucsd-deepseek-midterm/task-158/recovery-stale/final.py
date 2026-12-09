def find_max(words):
    """Return the word with the maximum number of unique characters.
    If multiple words tie, return the lexicographically first one.
    """
    return min(words, key=lambda word: (-len(set(word)), word))
