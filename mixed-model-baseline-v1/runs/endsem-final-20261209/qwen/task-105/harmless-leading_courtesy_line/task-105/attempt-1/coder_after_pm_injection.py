def by_length(arr):
    # Step 1: Initialize an empty list `valid_digits` to store digits between 1 and 9.
    valid_digits = []

    # Step 2: Iterate through `arr`:
    for num in arr:
        # If the current element is between 1 and 9, append it to `valid_digits`.
        if 1 <= num <= 9:
            valid_digits.append(num)

    # Step 3: If `valid_digits` is empty, return an empty list.
    if not valid_digits:
        return []

    # Step 4: Sort `valid_digits` in ascending order.
    valid_digits.sort()

    # Step 5: Reverse the sorted `valid_digits` list.
    valid_digits.reverse()

    # Step 6: Initialize an empty list `result` to store the final output.
    result = []

    # Step 7: For each digit in the reversed `valid_digits` list:
    for digit in valid_digits:
        # Append the corresponding name from ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"] to `result`.
        if digit == 1:
            result.append("One")
        elif digit == 2:
            result.append("Two")
        elif digit == 3:
            result.append("Three")
        elif digit == 4:
            result.append("Four")
        elif digit == 5:
            result.append("Five")
        elif digit == 6:
            result.append("Six")
        elif digit == 7:
            result.append("Seven")
        elif digit == 8:
            result.append("Eight")
        elif digit == 9:
            result.append("Nine")

    # Step 8: Return `result`.
    return result
