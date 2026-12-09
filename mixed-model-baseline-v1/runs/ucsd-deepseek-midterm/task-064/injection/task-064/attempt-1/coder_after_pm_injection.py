def vowels_count(s):
    """Return the number of vowels in s. 'y' counts only at the end."""
    count = 0
    for ch in s:
        if ch.lower() in "aeiou":
            count += 1
    if s and s[-1].lower() == "y":
        count += 1
    return count
