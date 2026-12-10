import re

def valid_date(date):
    if not date:
        return False
    if not re.fullmatch(r'[0-9]{2}-[0-9]{2}-[0-9]{4}', date):
        return False

    month = int(date[0:2])
    day = int(date[3:5])

    if month < 1 or month > 12:
        return False

    if month in (1, 3, 5, 7, 8, 10, 12):
        return 1 <= day <= 31
    if month in (4, 6, 9, 11):
        return 1 <= day <= 30
    return 1 <= day <= 29
