def count_distinct_characters(string: str) -> int:
    seen = set()
    for ch in string:
        if ch.isalpha():
            seen.add(ch.lower())
        else:
            seen.add(ch)
    return len(seen)
