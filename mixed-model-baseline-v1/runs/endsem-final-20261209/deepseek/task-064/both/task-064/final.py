def vowels_count(s):
    """Return the number of vowels in s.

    Counts 'a', 'e', 'i', 'o', and 'u' anywhere, case-insensitively.
    Counts 'y' only when it is the final character.
    """
    count = sum(1 for char in s if char.lower() in "aeiou")
    if s and s[-1].lower() == "y":
        count += 1
    return count
