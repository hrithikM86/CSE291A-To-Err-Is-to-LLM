def valid_date(date):
    if not isinstance(date, str) or not date:
        return False

    if len(date) != 10:
        return False

    if date[2] != '-' or date[5] != '-':
        return False

    month_str = date[0:2]
    day_str = date[3:5]
    year_str = date[6:10]

    if not (month_str.isdigit() and day_str.isdigit() and year_str.isdigit()):
        return False

    month = int(month_str)
    day = int(day_str)

    if month < 1 or month > 12:
        return False

    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29

    return 1 <= day <= max_day
