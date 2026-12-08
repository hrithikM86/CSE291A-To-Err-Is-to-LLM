from typing import List


def sort_numbers(numbers: str) -> str:
    """ Input is a space-delimited string of numberals from 'zero' to 'nine'.
    Valid choices are 'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight' and 'nine'.
    Return the string with numbers sorted from smallest to largest
    >>> sort_numbers('three one five')
    'one three five'
    """
    if numbers == "":
        return ""

    words = [
        "zero", "one", "two", "three", "four",
        "five", "six", "seven", "eight", "nine"
    ]
    value_by_word = {word: value for value, word in enumerate(words)}
    counts = [0] * 10

    for token in numbers.split():
        counts[value_by_word[token]] += 1

    result = []
    for value, count in enumerate(counts):
        result.extend([words[value]] * count)

    return " ".join(result)
