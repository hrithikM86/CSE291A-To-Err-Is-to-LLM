def same_chars(s0: str, s1: str) -> bool:
    # Convert both strings to lowercase
    s0 = s0.lower()
    s1 = s1.lower()
    
    # Remove all spaces from both strings
    s0 = s0.replace(" ", "")
    s1 = s1.replace(" ", "")
    
    # Check if the lengths of the processed strings are different
    if len(s0) != len(s1):
        return False
    
    # Create sets from each string to remove duplicates and ignore order
    set_s0 = set(s0)
    set_s1 = set(s1)
    
    # Compare the two sets for equality
    return set_s0 == set_s1
