def next_smallest(lst):
    smallest = None
    second_smallest = None

    for x in lst:
        if smallest is None or x < smallest:
            second_smallest = smallest
            smallest = x
        elif x > smallest and (second_smallest is None or x < second_smallest):
            second_smallest = x

    return second_smallest
