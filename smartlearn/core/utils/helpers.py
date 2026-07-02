from datetime import datetime
from django.utils.translation import gettext as _


def get_greeting(user=None):
    """Returns a localised greeting based on the time of day."""
    hour = datetime.now().hour
    if hour < 12:
        greeting = _("Good morning")
    elif hour < 17:
        greeting = _("Good afternoon")
    else:
        greeting = _("Good evening")

    if user:
        name = user.get_short_name() or user.get_full_name() or user.username
        return f"{greeting}, {name}!"
    return greeting


def format_fcfa(amount):
    """Format amount in FCFA (Central African CFA franc)."""
    return f"{amount:,.0f} FCFA"


def get_academic_year():
    """Returns the current Cameroonian academic year string e.g. 2024/2025."""
    now = datetime.now()
    if now.month >= 9:
        return f"{now.year}/{now.year + 1}"
    return f"{now.year - 1}/{now.year}"
