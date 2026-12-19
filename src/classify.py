"""Turn one set of sensor readings into a Safe / Caution / Unsafe screening result.

The limits are screening values for this example project. They are NOT a
drinking-water test: bacteria and chemicals are not measured.
"""

import math

SAFE, CAUTION, UNSAFE = "Safe", "Caution", "Unsafe"
_SEVERITY = {SAFE: 0, CAUTION: 1, UNSAFE: 2}

# Accepted physical ranges. Values outside them mean a broken sensor or bad input.
LIMITS = {"ph": (0.0, 14.0), "turbidity": (0.0, 3000.0), "temperature": (-10.0, 60.0)}


def validate(name, value):
    """Return value as a float, or raise ValueError if it is not a usable reading."""
    low, high = LIMITS[name]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return float(value)


def check_ph(ph):
    """pH 6.5-8.5 is Safe, 6.0-9.0 is Caution, anything else is Unsafe."""
    if 6.5 <= ph <= 8.5:
        return SAFE, None
    level = CAUTION if 6.0 <= ph <= 9.0 else UNSAFE
    return level, f"pH {ph:.1f} is outside 6.5-8.5"


def check_turbidity(ntu):
    """Up to 5 NTU is Safe, up to 25 NTU is Caution, above that is Unsafe."""
    if ntu <= 5:
        return SAFE, None
    level = CAUTION if ntu <= 25 else UNSAFE
    return level, f"turbidity {ntu:.1f} NTU is above 5 NTU"


def check_temperature(celsius):
    """Warm water (above 30 C) helps algae grow, so it raises a Caution."""
    if celsius <= 30:
        return SAFE, None
    return CAUTION, f"temperature {celsius:.1f} C is above 30 C"


def classify(ph, turbidity, temperature):
    """Return (level, reasons). The worst single measurement decides the level."""
    results = [
        check_ph(validate("ph", ph)),
        check_turbidity(validate("turbidity", turbidity)),
        check_temperature(validate("temperature", temperature)),
    ]
    level = max((result[0] for result in results), key=_SEVERITY.get)
    reasons = [reason for _, reason in results if reason]
    return level, reasons
