from typing import List, Any


def filter_integers(values: List[Any]) -> List[int]:
    """ Filter given list of any python values only for integers
    >>> filter_integers(['a', 3.14, 5])
    [5]
    >>> filter_integers([1, 2, 3, 'abc', {}, []])
    [1, 2, 3]
    """
    integers = []
    for value in values:
        if isinstance(value, int) and not isinstance(value, bool):
            integers.append(value)
        elif isinstance(value, float) and value.is_integer():
            integers.append(int(value))
    return integers
