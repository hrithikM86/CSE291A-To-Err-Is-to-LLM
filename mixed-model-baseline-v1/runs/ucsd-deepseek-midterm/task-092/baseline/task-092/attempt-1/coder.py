import math
import numbers


def any_int(x, y, z):
    def is_integer_value(value):
        if isinstance(value, bool):
            return False
        if not isinstance(value, numbers.Real):
            return False
        try:
            if isinstance(value, float) and not math.isfinite(value):
                return False
            return value == int(value)
        except (ValueError, OverflowError, TypeError):
            return False

    if not (is_integer_value(x) and is_integer_value(y) and is_integer_value(z)):
        return False

    return x + y == z or x + z == y or y + z == x
