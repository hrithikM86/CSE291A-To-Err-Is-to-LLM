def Strongest_Extension(class_name, extensions):
    best_strength = None
    best_extension = ""

    for extension in extensions:
        cap = sum(1 for ch in extension if ch.isupper())
        sm = sum(1 for ch in extension if ch.islower())
        strength = cap - sm

        if best_strength is None or strength > best_strength:
            best_strength = strength
            best_extension = extension

    return class_name + "." + best_extension
