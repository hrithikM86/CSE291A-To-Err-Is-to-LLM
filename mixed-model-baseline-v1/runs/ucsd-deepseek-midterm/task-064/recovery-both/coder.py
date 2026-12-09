def vowels_count(s):
    """Return the number of vowels in s.

    Vowels are a, e, i, o, u case-insensitively. 'y' is counted only
    when it is the final character of the word.
    """
    if not s:
        return 0

    count = 0
    for char in s:
        if char.lower() in "aeiou":
            count += 1

    if s[-1].lower() == "y":
        count += 1

    return count
