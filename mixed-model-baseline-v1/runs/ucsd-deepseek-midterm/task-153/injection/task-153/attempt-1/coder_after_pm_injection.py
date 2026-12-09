def Strongest_Extension(class_name, extensions):
    if not extensions:
        return class_name

    strongest = extensions[0]
    max_strength = None

    for extension in extensions:
        cap = sum(1 for ch in extension if ch.isupper())
        sm = sum(1 for ch in extension if ch.islower())
        strength = cap - sm

        if max_strength is None or strength > max_strength:
            max_strength = strength
            strongest = extension

    return class_name + "." + strongest
