import pytest
from loan_to_salesforce import format_address, get_field, parse_currency


# ── get_field ──────────────────────────────────────────────────────────────────

def test_get_field_returns_value():
    parsed = {"borrower_name": {"value": "Jane Doe", "type": "string"}}
    assert get_field(parsed, "borrower_name") == "Jane Doe"


def test_get_field_missing_key_returns_none():
    assert get_field({}, "missing") is None


def test_get_field_none_field_returns_none():
    assert get_field({"key": None}, "key") is None


def test_get_field_false_field_returns_none():
    # Sensible sometimes returns False for an unextracted field
    assert get_field({"key": False}, "key") is None


# ── parse_currency ─────────────────────────────────────────────────────────────

def test_parse_currency_string_with_commas():
    assert parse_currency("450,000.00") == 450000.0


def test_parse_currency_none_returns_none():
    assert parse_currency(None) is None


def test_parse_currency_int():
    assert parse_currency(500000) == 500000.0


def test_parse_currency_float_string():
    assert parse_currency("1234.56") == 1234.56


# ── format_address ─────────────────────────────────────────────────────────────

def test_format_address_all_components():
    parsed = {
        "property_street": {"value": "123 Main St"},
        "property_city":   {"value": "Springfield"},
        "property_state":  {"value": "IL"},
        "property_zip":    {"value": "62701"},
    }
    assert format_address(parsed) == "123 Main St, Springfield, IL 62701"


def test_format_address_street_and_state_only():
    parsed = {
        "property_street": {"value": "123 Main St"},
        "property_city":   None,
        "property_state":  {"value": "IL"},
        "property_zip":    None,
    }
    assert format_address(parsed) == "123 Main St, IL"


def test_format_address_street_only():
    parsed = {
        "property_street": {"value": "123 Main St"},
        "property_city":   None,
        "property_state":  None,
        "property_zip":    None,
    }
    assert format_address(parsed) == "123 Main St"


def test_format_address_all_missing():
    assert format_address({}) is None
