from typing import List

def remove_duplicates(numbers: List[int]) -> List[int]:
    """
    From a list of integers, remove all elements that occur more than once.
    Keep order of elements left the same as in the input.
    >>> remove_duplicates([1, 2, 3, 2, 4])
    [1, 3, 4]
    """
    result = []  # List to store the final output
    seen = {}  # Dictionary to keep track of seen elements

    for number in numbers:
        if number not in seen:
            result.append(number)  # Add the number to the result if it's not seen before
            seen[number] = True  # Mark the number as seen

    return result
