def how_many_times(string: str, substring: str) -> int:
    if not string:
        return 0
    count = 0
    substring_length = len(substring)
    for i in range(len(string) - substring_length + 1):
        if string[i:i + substring_length] == substring:
            count += 1
    return count
