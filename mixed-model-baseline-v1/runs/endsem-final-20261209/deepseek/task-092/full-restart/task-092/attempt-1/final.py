def any_int(x, y, z):
    if type(x) is not int or type(y) is not int or type(z) is not int:
        return False
    return x == y + z or y == x + z or z == x + y
