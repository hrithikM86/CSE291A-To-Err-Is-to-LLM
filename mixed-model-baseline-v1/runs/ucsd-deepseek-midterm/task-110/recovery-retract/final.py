def exchange(lst1, lst2):
    odd_count_lst1 = sum(1 for n in lst1 if n % 2 != 0)
    even_count_lst2 = sum(1 for n in lst2 if n % 2 == 0)
    return "YES" if odd_count_lst1 <= even_count_lst2 else "NO"
