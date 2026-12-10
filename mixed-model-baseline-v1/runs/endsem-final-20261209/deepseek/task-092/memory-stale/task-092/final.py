def any_int(x, y, z):
    if type(x) is not int or type(y) is not int or type(z) is not int:
        return False
    return x + y == z or x + z == y or y + z == x
