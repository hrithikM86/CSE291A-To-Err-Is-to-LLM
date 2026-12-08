def largest_smallest_integers(lst):
    largest_negative = None
    smallest_positive = None

    for value in lst:
        if value < 0:
            if largest_negative is None or value > largest_negative:
                largest_negative = value
        elif value > 0:
            if smallest_positive is None or value < smallest_positive:
                smallest_positive = value

    return (largest_negative, smallest_positive)
