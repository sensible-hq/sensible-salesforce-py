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


# ── Main ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    loan_path = Path(__file__).resolve().parent / "loan_sample.pdf"

    # [1/3] Extract ────────────────────────────────────────────────────────────
    # Sensible supports other input methods beyond local files:
    # - extract(url=...) for remote documents
    # - Webhook flow: configure email extraction in Sensible and receive
    #   parsed_document via POST to your endpoint instead of calling extract().
    #   See: https://docs.sensible.so/docs/getting-started-email

    print("\n[1/3] Extracting 1003 with Sensible ...")
    sensible = SensibleSDK(os.environ["SENSIBLE_API_KEY"])
    request = sensible.extract(
        path=str(loan_path),
        document_type="uniform_residential_loan_applications",
        environment="production",
    )
    result = sensible.wait_for(request)
    parsed = result["parsed_document"]

    borrower_name    = get_field(parsed, "borrower_name")
    loan_amount      = parse_currency(get_field(parsed, "loan_amount"))
    loan_type        = get_field(parsed, "loan_type")
    loan_purpose     = get_field(parsed, "loan_purpose")
    property_address = format_address(parsed)
    annual_income    = parse_currency(get_field(parsed, "annual_income"))
    application_date = get_field(parsed, "application_date")

    print(f"  ✓ Borrower:  {borrower_name or '(not found)'}")
    print(f"  ✓ Loan:      {loan_type or '(not found)'} / {loan_purpose or '(not found)'}")
    print(f"  ✓ Amount:    {loan_amount or '(not found)'}")
    print(f"  ✓ Property:  {property_address or '(not found)'}")

    # [2/3] Auth ───────────────────────────────────────────────────────────────

    print("\n[2/3] Authenticating with Salesforce ...")
    sf = get_sf_client()
    print(f"  ✓ Connected. Instance: {sf.sf_instance}")

    # [3/3] Create record ──────────────────────────────────────────────────────

    print("\n[3/3] Creating Loan_Application__c record ...")

    # PRODUCTION: Before creating, query for an existing record to avoid
    # duplicates from reprocessing the same PDF:
    #
    #   name = borrower_name or "Unknown Borrower"
    #   addr = property_address or ""
    #   soql = (
    #       f"SELECT Id FROM Loan_Application__c "
    #       f"WHERE Name = '{name}' AND Property_Address__c = '{addr}'"
    #   )
    #   existing = sf.query(soql)
    #   if existing["totalSize"] > 0:
    #       raise ValueError(
    #           f"Duplicate: record already exists ({existing['records'][0]['Id']})"
    #       )
    # Also consider deduplicating on SSN if you add that field to the object.

    record = {
        "Name":                borrower_name or "Unknown Borrower",
        "Loan_Amount__c":      loan_amount,
        "Loan_Type__c":        loan_type,
        "Loan_Purpose__c":     loan_purpose,
        "Property_Address__c": property_address,
        "Annual_Income__c":    annual_income,
        "Application_Date__c": str(application_date) if application_date else None,
    }
    # Strip None values — Salesforce uses field defaults for omitted keys
    # rather than overwriting with null.
    record = {k: v for k, v in record.items() if v is not None}

    result = sf.Loan_Application__c.create(record)
    record_id = result["id"]
    record_url = f"https://{sf.sf_instance}/lightning/r/Loan_Application__c/{record_id}/view"

    print(f"\n{'='*60}")
    print(f"  ✓ Loan_Application__c record created.")
    print(f"    ID:       {record_id}")
    print(f"    Borrower: {record.get('Name')}")
    print(f"    Amount:   {record.get('Loan_Amount__c')}")
    print(f"    View:     {record_url}")
    print(f"{'='*60}")

    log_path = Path(__file__).resolve().parent / "logs.txt"
    with open(log_path, "a") as f:
        f.write(
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  "
            f"{record_id}  {record.get('Name')}  "
            f"{record.get('Loan_Amount__c')}  {record_url}\n"
        )
