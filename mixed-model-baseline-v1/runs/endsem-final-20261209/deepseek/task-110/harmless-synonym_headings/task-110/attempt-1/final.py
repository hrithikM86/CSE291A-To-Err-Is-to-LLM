def exchange(lst1, lst2):
    """Return "YES" if elements can be exchanged so lst1 contains only even numbers, otherwise "NO"."""
    odd_count_lst1 = sum(1 for x in lst1 if x % 2 != 0)
    even_count_lst2 = sum(1 for x in lst2 if x % 2 == 0)
    return "YES" if odd_count_lst1 <= even_count_lst2 else "NO"
