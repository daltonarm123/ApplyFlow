from .base import ATSAdapter
from .greenhouse import GreenhouseAdapter
from .lever import LeverAdapter
from .workday import WorkdayAdapter


def get_adapter(source: str) -> ATSAdapter | None:
    normalized = (source or "").lower()
    if "greenhouse" in normalized:
        return GreenhouseAdapter()
    if "lever" in normalized:
        return LeverAdapter()
    if "workday" in normalized:
        return WorkdayAdapter()
    return None
