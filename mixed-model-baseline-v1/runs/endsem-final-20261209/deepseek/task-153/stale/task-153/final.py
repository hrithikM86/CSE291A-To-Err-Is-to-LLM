def Strongest_Extension(class_name, extensions):
    if not extensions:
        return class_name

    strongest = extensions[0]
    max_strength = (
        sum(1 for ch in strongest if ch.isupper())
        - sum(1 for ch in strongest if ch.islower())
    )

    for extension in extensions[1:]:
        strength = (
            sum(1 for ch in extension if ch.isupper())
            - sum(1 for ch in extension if ch.islower())
        )
        if strength > max_strength:
            max_strength = strength
            strongest = extension

    return f"{class_name}.{strongest}"
