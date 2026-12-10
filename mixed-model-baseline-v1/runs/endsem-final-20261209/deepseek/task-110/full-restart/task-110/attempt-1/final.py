def exchange(lst1, lst2):
    """Return "YES" if elements can be exchanged to make lst1 all even, else "NO"."""
    odd_count_lst1 = sum(1 for n in lst1 if n % 2 != 0)
    even_count_lst2 = sum(1 for n in lst2 if n % 2 == 0)
    return "YES" if odd_count_lst1 <= even_count_lst2 else "NO"
