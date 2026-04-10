---
name: Sensible → Salesforce 1003 Loan Application Integration
description: Design spec for a tutorial + sample Python integration that extracts 1003 loan application data with Sensible and imports it into a Salesforce custom Loan_Application__c object
type: project
---

# Sensible → Salesforce 1003 Integration — Design Spec

**Date:** 2026-04-10  
**Repo to create:** `sensible-salesforce-py`  
**Tutorial saved as:** `README.md` inside the repo

---

## Overview

A proof-of-concept Python integration that extracts data from a Uniform Residential Loan Application (Form 1003) PDF using Sensible, then creates a `Loan_Application__c` record in Salesforce. Modeled after the `sensible-quickbooks-py` tutorial in structure and tone.

---

## Key Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Salesforce object | Custom `Loan_Application__c` | No built-in Loan object in standard Salesforce (FSC-only); custom object is idiomatic for non-FSC orgs |
| Field count | 6 custom fields + standard `Name` | Keeps manual setup fast; tutorial notes users can extend |
| Auth approach | Username + password + security token | Simpler than browser OAuth for tutorial audience; consistent with `simple_salesforce` defaults |
| Object setup | Manual (Salesforce Setup UI) | Automated Metadata API setup would be more complex than the import logic — wrong focus for a tutorial |
| Duplicate handling | Always create, no check | Testing UX: users run the sample PDF repeatedly. Duplicate guard is a `PRODUCTION:` comment |
| Repo structure | Mirror `sensible-quickbooks-py` exactly | Consistent tutorial series experience |

---

## Repo Structure

```
sensible-salesforce-py/
├── README.md                    ← full tutorial
├── loan_to_salesforce.py        ← main script
├── sf_auth.py                   ← auth helper + PRODUCTION: notes
├── salesforce-setup.py          ← connection verifier: confirms object + fields exist
├── loan_sample.pdf              ← sample 1003 (placeholder)
└── logs.txt                     ← created at runtime, one line per imported record
```

---

## Field Mapping

### Standard field
- `Name` ← `borrower_name` (Sensible)

### 6 custom fields on `Loan_Application__c`

| Salesforce Field | Type | Sensible Field | Notes |
|---|---|---|---|
| `Loan_Amount__c` | Currency | `loan_amount` | |
| `Loan_Type__c` | Picklist | `loan_type` | Values: Conventional, FHA, VA, USDA |
| `Loan_Purpose__c` | Picklist | `loan_purpose` | Values: Purchase, Refinance, Cash-out Refinance |
| `Property_Address__c` | TextArea | `property_address` | Concatenated from address components |
| `Annual_Income__c` | Currency | `annual_income` | |
| `Application_Date__c` | Date | `application_date` | |

Tutorial includes a callout: "This maps a representative subset of 1003 fields. Add more fields to `Loan_Application__c` and extend the mapping dict in the script."

---

## Script Flow

### `loan_to_salesforce.py` — 3-step numbered output

```
[1/3] Extracting 1003 with Sensible ...
[2/3] Authenticating with Salesforce ...
[3/3] Creating Loan_Application__c record ...
```

1. **Extract** — calls Sensible's `uniform_residential_loan_applications` document type on `loan_sample.pdf`, reads `parsed_document`
2. **Auth** — calls `get_sf_client()` from `sf_auth.py`
3. **Create** — calls `sf.Loan_Application__c.create({...})`, prints record ID + Salesforce deep link, appends to `logs.txt`

`PRODUCTION:` comment at step 3 shows how to query for duplicates before creating.

### `sf_auth.py`

- `get_sf_client()` — returns a `Salesforce` instance using `SF_USERNAME`, `SF_PASSWORD`, `SF_SECURITY_TOKEN`
- `domain="test"` for sandbox; `PRODUCTION:` comment says change to `domain="login"`
- Additional `PRODUCTION:` notes: Connected App OAuth, JWT Bearer flow, Named Credentials

### `salesforce-setup.py`

- Calls `get_sf_client()`
- Calls `sf.describe()` to find `Loan_Application__c`
- Lists field names on the object
- Exits with a clear error message if object or any expected field is missing

---

## README/Tutorial Structure

1. Proof-of-concept callout (not for production)
2. Overview paragraph
3. Use cases (3 scenarios: mortgage broker, regional lender, vertical SaaS)
4. Setup: Sensible — clone `uniform_residential_loan_applications` from template library
5. Setup: Salesforce — create `Loan_Application__c` object + 6 fields (table with field name / type / description)
6. Setup: Python — `git clone`, `pip install sensible-sdk simple-salesforce`, env vars
7. Verify connection — `python salesforce-setup.py`
8. Run — `python loan_to_salesforce.py`
9. Expected output — sample terminal output
10. Field mapping table + "add more fields" callout
11. Scaling options — batch, email-triggered, other document types
12. Production considerations — points to `PRODUCTION:` comments in `sf_auth.py`

---

## Environment Variables

| Variable | Source |
|---|---|
| `SENSIBLE_API_KEY` | Sensible account page |
| `SF_USERNAME` | Salesforce username |
| `SF_PASSWORD` | Salesforce password |
| `SF_SECURITY_TOKEN` | Salesforce security token (Profile > Reset My Security Token) |

---

## Out of Scope

- Automated object/field creation via Metadata API
- Duplicate detection (covered by `PRODUCTION:` comment)
- Multi-record / batch processing (covered in Scaling section as narrative only)
- FSC `ResidentialLoanApplication__c` (noted as an alternative in the tutorial)
- Linking to Contact or Account records (noted as a production pattern)
