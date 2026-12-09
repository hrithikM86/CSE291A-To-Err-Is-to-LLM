def valid_date(date):
    if not isinstance(date, str) or not date:
        return False
    if len(date) != 10:
        return False
    if date[2] != '-' or date[5] != '-':
        return False

    month_s = date[0:2]
    day_s = date[3:5]
    year_s = date[6:10]

    if not (
        all('0' <= c <= '9' for c in month_s)
        and all('0' <= c <= '9' for c in day_s)
        and all('0' <= c <= '9' for c in year_s)
    ):
        return False

    month = int(month_s)
    day = int(day_s)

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

    return day <= max_day
