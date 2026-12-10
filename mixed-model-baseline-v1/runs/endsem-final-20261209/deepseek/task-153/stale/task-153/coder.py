def Strongest_Extension(class_name, extensions):
    if not extensions:
        return class_name

    best_extension = extensions[0]
    best_strength = (
        sum(1 for ch in best_extension if ch.isupper())
        - sum(1 for ch in best_extension if ch.islower())
    )

    for extension in extensions[1:]:
        strength = (
            sum(1 for ch in extension if ch.isupper())
            - sum(1 for ch in extension if ch.islower())
        )
        if strength > best_strength:
            best_strength = strength
            best_extension = extension

    return class_name + "." + best_extension
