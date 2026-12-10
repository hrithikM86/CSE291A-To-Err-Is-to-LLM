def Strongest_Extension(class_name, extensions):
    if not extensions:
        raise ValueError("extensions must be a non-empty list")

    best_extension = extensions[0]
    best_strength = sum(1 for c in best_extension if c.isupper()) - sum(
        1 for c in best_extension if c.islower()
    )

    for extension in extensions[1:]:
        strength = sum(1 for c in extension if c.isupper()) - sum(
            1 for c in extension if c.islower()
        )
        if strength > best_strength:
            best_extension = extension
            best_strength = strength

    return class_name + "." + best_extension
