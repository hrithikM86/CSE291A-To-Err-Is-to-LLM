def valid_date(date):
    if not isinstance(date, str) or not date:
        return False

    if len(date) != 10:
        return False

    if date[2] != '-' or date[5] != '-':
        return False

    if not (
        all('0' <= c <= '9' for c in date[:2])
        and all('0' <= c <= '9' for c in date[3:5])
        and all('0' <= c <= '9' for c in date[6:])
    ):
        return False

    month = int(date[:2])
    day = int(date[3:5])

    if month < 1 or month > 12:
        return False

    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29

    if day < 1 or day > max_day:
        return False

    return True
