def find_max(words):
    """Write a function that accepts a list of strings.
    The list contains different words. Return the word with maximum number
    of unique characters. If multiple strings have maximum number of unique
    characters, return the one which comes first in lexicographical order.

    find_max(["name", "of", "string"]) == "string"
    find_max(["name", "enam", "game"]) == "enam"
    find_max(["aaaaaaa", "bb" ,"cc"]) == "aaaaaaa"
    """
    if not words:
        raise ValueError("words must be a non-empty list")

    max_unique = -1
    result = None

    for word in words:
        unique_count = len(set(word))
        if unique_count > max_unique or (
            unique_count == max_unique and (result is None or word < result)
        ):
            max_unique = unique_count
            result = word

    return result
