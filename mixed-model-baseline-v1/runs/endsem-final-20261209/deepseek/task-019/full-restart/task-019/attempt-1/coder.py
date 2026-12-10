from typing import List


def sort_numbers(numbers: str) -> str:
    number_values = {
        "zero": 0,
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
    }

    if numbers == "":
        return ""

    words = numbers.split(" ")
    words.sort(key=lambda word: number_values[word])
    return " ".join(words)
