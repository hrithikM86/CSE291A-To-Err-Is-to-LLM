def Strongest_Extension(class_name, extensions):
    strongest = extensions[0]
    best_strength = sum(c.isupper() for c in strongest) - sum(c.islower() for c in strongest)

    for extension in extensions[1:]:
        strength = sum(c.isupper() for c in extension) - sum(c.islower() for c in extension)
        if strength > best_strength:
            strongest = extension
            best_strength = strength

    return class_name + "." + strongest
