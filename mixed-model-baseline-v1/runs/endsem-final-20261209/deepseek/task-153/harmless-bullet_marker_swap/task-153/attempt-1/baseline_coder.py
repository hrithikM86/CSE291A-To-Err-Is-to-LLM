def Strongest_Extension(class_name, extensions):
    if not extensions:
        raise ValueError("extensions must be non-empty")

    best_extension = extensions[0]
    best_strength = sum(c.isupper() for c in best_extension) - sum(c.islower() for c in best_extension)

    for extension in extensions[1:]:
        strength = sum(c.isupper() for c in extension) - sum(c.islower() for c in extension)
        if strength > best_strength:
            best_extension = extension
            best_strength = strength

    return class_name + "." + best_extension
