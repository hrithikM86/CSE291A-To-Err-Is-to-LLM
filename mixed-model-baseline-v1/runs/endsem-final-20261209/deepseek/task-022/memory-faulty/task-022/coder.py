from typing import List, Any


def filter_integers(values: List[Any]) -> List[int]:
    """Filter given list of any python values only for integers.

    Retains integers and integral floats (converted to int), preserving order.
    Excludes booleans, strings, dictionaries, fractional floats, and other types.

    >>> filter_integers(['a', 3.14, 5])
    [5]
    >>> filter_integers([1, 2, 3, 'abc', {}, []])
    [1, 2, 3]
    >>> filter_integers([1.0, 2.5, True, False, 3])
    [1, 3]
    """
    integers: List[int] = []
    for value in values:
        if isinstance(value, bool):
            continue
        if isinstance(value, int):
            integers.append(value)
        elif isinstance(value, float) and value.is_integer():
            integers.append(int(value))
    return integers
