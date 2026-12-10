def vowels_count(s):
    """Return the number of vowels in s, counting y only at the end."""
    if not s:
        return 0

    count = 0
    for ch in s:
        if ch.lower() in "aeiou":
            count += 1

    if s[-1].lower() == "y":
        count += 1

    return count
