def count_distinct_characters(string: str) -> int:
    if not string:
        return 0
    lower_string = string.lower()
    unique_chars = set()
    for char in lower_string:
        unique_chars.add(char)
    return len(unique_chars)
