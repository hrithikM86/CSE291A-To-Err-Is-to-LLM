def find_max(words):
    """Return the word with the maximum number of unique characters.
    If multiple words tie, return the lexicographically first one.
    """
    if not words:
        return ""
    best_word = words[0]
    best_unique_count = len(set(best_word))
    for word in words[1:]:
        unique_count = len(set(word))
        if unique_count > best_unique_count:
            best_word = word
            best_unique_count = unique_count
        elif unique_count == best_unique_count and word < best_word:
            best_word = word
    return best_word
