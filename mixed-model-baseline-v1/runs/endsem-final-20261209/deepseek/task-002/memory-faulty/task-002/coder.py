def truncate_number(number: float) -> float:
    """Return the decimal part of a number according to the specified rules."""
    if isinstance(number, bool) or not isinstance(number, (int, float)):
        raise TypeError("number must be a float")

    if number < 0:
        return number - int(number)

    if number == int(number):
        return 0.0

    return 1.0 - (number - int(number))
