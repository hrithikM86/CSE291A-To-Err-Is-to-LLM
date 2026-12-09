def exchange(lst1, lst2):
    if all(x % 2 == 0 for x in lst1):
        return "YES"
    if not any(x % 2 == 0 for x in lst2):
        return "NO"

    odd_count_lst1 = sum(1 for x in lst1 if x % 2 != 0)
    even_count_lst2 = sum(1 for x in lst2 if x % 2 == 0)

    return "YES" if odd_count_lst1 == even_count_lst2 else "NO"
