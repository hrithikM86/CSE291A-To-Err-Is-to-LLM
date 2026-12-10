def bf(planet1, planet2):
    planets = (
        "Mercury",
        "Venus",
        "Earth",
        "Mars",
        "Jupiter",
        "Saturn",
        "Uranus",
        "Neptune",
    )

    if planet1 not in planets or planet2 not in planets:
        return ()

    i1 = planets.index(planet1)
    i2 = planets.index(planet2)

    if i1 == i2:
        return ()

    lo = min(i1, i2)
    hi = max(i1, i2)

    return tuple(planets[lo + 1:hi])
