def Strongest_Extension(class_name, extensions):
    if not extensions:
        raise ValueError("extensions must be non-empty")

    def strength(extension):
        cap = sum(1 for ch in extension if ch.isupper())
        sm = sum(1 for ch in extension if ch.islower())
        return cap - sm

    best_extension = extensions[0]
    best_strength = strength(best_extension)

    for extension in extensions[1:]:
        current_strength = strength(extension)
        if current_strength > best_strength:
            best_extension = extension
            best_strength = current_strength

    return class_name + "." + best_extension
