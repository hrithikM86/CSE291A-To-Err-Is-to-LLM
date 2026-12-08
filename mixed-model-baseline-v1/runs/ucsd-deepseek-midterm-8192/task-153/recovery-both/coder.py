def Strongest_Extension(class_name, extensions):
    def strength(extension):
        cap = 0
        sm = 0
        for char in extension:
            if char.isupper():
                cap += 1
            elif char.islower():
                sm += 1
        return cap - sm

    best_extension = extensions[0]
    best_strength = strength(best_extension)

    for extension in extensions[1:]:
        current_strength = strength(extension)
        if current_strength > best_strength:
            best_extension = extension
            best_strength = current_strength

    return class_name + "." + best_extension
