from typing import List


def sort_numbers(numbers: str) -> str:
    number_map = {
        'zero': 0,
        'one': 1,
        'two': 2,
        'three': 3,
        'four': 4,
        'five': 5,
        'six': 6,
        'seven': 7,
        'eight': 8,
        'nine': 9,
    }

    if not numbers:
        return ""

    valid_words = [word for word in numbers.split() if word in number_map]
    valid_words.sort(key=lambda word: number_map[word])

    return " ".join(valid_words)
