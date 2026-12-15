"""Academic reference component. All rules passed by the caller are test fixtures."""
from decimal import Decimal, InvalidOperation


def age_on(birth, cutoff):
    birthday_ahead = (birth.month, birth.day) > (cutoff.month, cutoff.day)
    return cutoff.year - birth.year - int(birthday_ahead)


def evaluate(rules, programme, cycle, mark, birth, cutoff):
    try:
        percent = Decimal(str(mark))
        if not percent.is_finite() or not 0 <= percent <= 100:
            return "INVALID"
        if percent != percent.quantize(Decimal("0.01")):
            return "INVALID"
    except (InvalidOperation, ValueError):
        return "INVALID"
    if birth is None or cutoff is None or birth > cutoff:
        return "INVALID"
    age = age_on(birth, cutoff)
    rule = rules.get((programme, cycle))
    if rule is None or not rule["approved"]:
        return "REVIEW"
    if percent < rule["minimum"]:
        return "INELIGIBLE"
    if age < rule["youngest"]:
        return "INELIGIBLE"
    if rule["oldest"] is not None and age > rule["oldest"]:
        return "INELIGIBLE"
    return "ELIGIBLE"

