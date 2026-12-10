def any_int(x, y, z):
    '''
    Create a function that takes 3 numbers.
    Returns true if one of the numbers is equal to the sum of the other two, and all numbers are integers.
    Returns false in any other cases.
    '''
    if type(x) is not int or type(y) is not int or type(z) is not int:
        return False
    return x + y == z or x + z == y or y + z == x
