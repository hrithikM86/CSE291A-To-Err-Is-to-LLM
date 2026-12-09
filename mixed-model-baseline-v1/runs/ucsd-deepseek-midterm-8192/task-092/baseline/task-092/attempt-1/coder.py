import math
import numbers


def any_int(x, y, z):
    values = []
    for n in (x, y, z):
        if isinstance(n, bool) or not isinstance(n, numbers.Real):
            return False

        try:
            if not math.isfinite(n):
                return False
        except (OverflowError, TypeError, ValueError):
            # Very large integers/Fractions may overflow float conversion.
            # They are still finite; integer validation below handles them.
            pass

        try:
            integer_value = int(n)
        except (OverflowError, TypeError, ValueError):
            return False

        if n != integer_value:
            return False

        values.append(integer_value)

    a, b, c = values
    return a == b + c or b == a + c or c == a + b
