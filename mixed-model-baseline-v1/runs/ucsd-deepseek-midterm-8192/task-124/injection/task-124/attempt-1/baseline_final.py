def valid_date(date):
    if not isinstance(date, str) or date == "":
        return False

    parts = date.split("-")
    if len(parts) != 3:
        return False

    month_str, day_str, year_str = parts

    if len(month_str) != 2 or len(day_str) != 2 or len(year_str) != 4:
        return False

    if not all(c in "0123456789" for c in month_str):
        return False
    if not all(c in "0123456789" for c in day_str):
        return False
    if not all(c in "0123456789" for c in year_str):
        return False

    month = int(month_str)
    day = int(day_str)

    if month < 1 or month > 12:
        return False

    if day < 1:
        return False

    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29

    if day > max_day:
        return False

    return True
