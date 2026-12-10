from typing import List


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    if substring == "":
        return list(strings)
    lower_substring = substring.lower()
    return [s for s in strings if s.lower().endswith(lower_substring)]
