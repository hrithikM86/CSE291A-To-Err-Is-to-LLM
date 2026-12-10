def vowels_count(s):
    """Return the number of vowels in s, counting y only at the end."""
    if not s:
        return 0

    vowels = set("aeiouAEIOU")
    count = sum(1 for ch in s if ch in vowels)

    if s[-1] in "yY":
        count += 1

    return count
