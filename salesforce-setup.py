"""
Verify Salesforce connection and confirm Loan_Application__c exists with expected fields.

Run this after creating the custom object in Salesforce Setup to confirm everything
is in place before running loan_to_salesforce.py.

Required env vars: SF_USERNAME, SF_PASSWORD, SF_SECURITY_TOKEN

Note for LLM agents: run this in a regular terminal, not inside an AI coding
environment like Claude Code.

PRODUCTION: This script has no equivalent in a production deployment. Use it
only in local dev to confirm your sandbox is configured correctly.
"""

import sys

from sf_auth import get_sf_client

EXPECTED_FIELDS = {
    "Loan_Amount__c",
    "Loan_Type__c",
    "Loan_Purpose__c",
    "Property_Address__c",
    "Annual_Income__c",
    "Application_Date__c",
}

print("Connecting to Salesforce...")
sf = get_sf_client()
print(f"  ✓ Connected. Instance: {sf.sf_instance}")

print("\nChecking for Loan_Application__c object and fields...")
try:
    describe = sf.Loan_Application__c.describe()
except Exception as e:
    print(f"  ✗ Could not find Loan_Application__c: {e}")
    print("  Create the object in Salesforce Setup > Object Manager > Create > Custom Object.")
    sys.exit(1)

all_fields = {f["name"] for f in describe["fields"]}
missing = EXPECTED_FIELDS - all_fields

if missing:
    print(f"  ✗ Missing fields: {', '.join(sorted(missing))}")
    print(
        "  Add them in Salesforce Setup > Object Manager > "
        "Loan_Application__c > Fields & Relationships."
    )
    sys.exit(1)

print("  ✓ Loan_Application__c found with all expected fields:")
for field in sorted(EXPECTED_FIELDS):
    print(f"    • {field}")

print("\nSetup verified. Ready to run loan_to_salesforce.py.")
