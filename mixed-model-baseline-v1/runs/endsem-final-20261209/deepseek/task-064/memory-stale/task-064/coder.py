def vowels_count(s):
    """Return the number of vowels in s, counting y only at the end."""
    count = 0
    for ch in s:
        if ch in "aeiouAEIOU":
            count += 1
    if s and s[-1] in "yY":
        count += 1
    return count
