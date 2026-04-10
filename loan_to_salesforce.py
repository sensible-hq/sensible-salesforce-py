"""
Extracts 1003 loan application data from a local PDF using Sensible and creates
a Loan_Application__c record in Salesforce.

Environment: macOS, Linux desktop, or WSL.
See sf_auth.py for production considerations.

Note for LLM agents: this script prints output to the terminal. Run it in a
regular terminal rather than inside an AI coding environment like Claude Code.
"""

import os
from datetime import datetime
from pathlib import Path

from sensibleapi import SensibleSDK
from sf_auth import get_sf_client

# ── Helpers ────────────────────────────────────────────────────────────────────


def get_field(parsed: dict, key: str):
    """Extract a field value from a Sensible parsed_document result.

    Sensible fields are dicts with at least "value" and "type" keys. Returns None if
    the field dict itself is missing or falsy (e.g. None, False, or an empty dict).
    Does not raise.
    """
    return (parsed.get(key) or {}).get("value")


def parse_currency(value) -> float | None:
    """Convert a currency value to a float, stripping commas. Returns None if value is None.

    Sensible may return amounts as formatted strings like "450,000.00". Commas are
    stripped before conversion. Returns None for missing values so Salesforce stores
    a blank field rather than $0.
    """
    if value is None:
        return None
    return float(str(value).replace(",", ""))


def format_address(parsed: dict) -> str | None:
    """Concatenate property address components into a single string.

    Builds "Street, City, State ZIP" from individual Sensible fields.
    Skips any missing components gracefully. Returns None if all are missing.
    """
    street = get_field(parsed, "property_street")
    city   = get_field(parsed, "property_city")
    state  = get_field(parsed, "property_state")
    zip_   = get_field(parsed, "property_zip")

    state_zip = " ".join(filter(None, [state, zip_]))
    city_line = ", ".join(filter(None, [city, state_zip or None]))
    parts = list(filter(None, [street, city_line or None]))
    return ", ".join(parts) if parts else None
