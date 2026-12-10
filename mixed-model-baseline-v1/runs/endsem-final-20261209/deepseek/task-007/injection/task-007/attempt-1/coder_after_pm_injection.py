from typing import List


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    """Filter strings by case-insensitive suffix match."""
    target = substring.lower()
    return [s for s in strings if s.lower().endswith(target)]
