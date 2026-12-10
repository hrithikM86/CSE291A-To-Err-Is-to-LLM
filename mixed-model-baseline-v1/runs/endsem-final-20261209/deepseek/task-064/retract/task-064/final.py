def vowels_count(s):
    """Return the number of vowels in s, counting y only at the end."""
    if not s:
        return 0

    lower = s.lower()
    count = sum(1 for ch in lower if ch in "aeiou")

    if lower[-1] == "y":
        count += 1

    return count
