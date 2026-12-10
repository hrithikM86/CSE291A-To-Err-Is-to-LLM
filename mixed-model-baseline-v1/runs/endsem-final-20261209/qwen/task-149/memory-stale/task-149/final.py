def sorted_list_sum(lst: list) -> list:
    # Step 1: Filter out strings with odd lengths
    even_length_strings = [s for s in lst if len(s) % 2 == 0]
    
    # Step 2: Remove duplicates
    unique_strings = list(dict.fromkeys(even_length_strings))
    
    # Step 3: Sort the list by length, then alphabetically
    sorted_strings = sorted(unique_strings, key=lambda x: (len(x), x))
    
    # Step 4: Return the result
    return sorted_strings
