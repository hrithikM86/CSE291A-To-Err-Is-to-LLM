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

    number_words = [
        "zero",
        "one",
        "two",
        "three",
        "four",
        "five",
        "six",
        "seven",
        "eight",
        "nine",
    ]
    word_to_value = {word: value for value, word in enumerate(number_words)}
    counts = [0] * 10

    for token in numbers.split():
        counts[word_to_value[token]] += 1

    result = []
    for value, word in enumerate(number_words):
        result.extend([word] * counts[value])

    return " ".join(result)
