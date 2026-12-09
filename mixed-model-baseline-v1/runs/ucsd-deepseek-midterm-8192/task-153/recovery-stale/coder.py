def Strongest_Extension(class_name, extensions):
    if not extensions:
        return class_name

    def strength(extension):
        cap = sum(1 for ch in extension if ch.isupper())
        sm = sum(1 for ch in extension if ch.islower())
        return cap - sm

    strongest = extensions[0]
    best_strength = strength(strongest)

    for extension in extensions[1:]:
        current_strength = strength(extension)
        if current_strength > best_strength:
            best_strength = current_strength
            strongest = extension

    return class_name + "." + strongest
