# Sensible to Salesforce Integration

> **This is a proof-of-concept tutorial.** It is not intended for production use. The credential handling and auth flow are intentionally simplified for local development. See the inline `PRODUCTION:` comments in `sf_auth.py` and `loan_to_salesforce.py` for what would need to change before deploying this anywhere real.

This topic describes extracting data from a mortgage loan application PDF using Sensible and creating a record in Salesforce using Python.

The integration follows a three-step flow:

1. Sensible extracts structured data from a Uniform Residential Loan Application (Form 1003) PDF.
2. The script authenticates with Salesforce using username, password, and security token.
3. The script creates a `Loan_Application__c` custom object record in Salesforce with the extracted data.

## Use cases

**Mortgage broker intake.** A broker receives dozens of 1003 PDFs per week from borrowers. Instead of manually keying each application into Salesforce, the broker drops the PDF into a folder and runs the script. Sensible extracts the borrower name, loan amount, property address, and other fields. The script creates a loan record in Salesforce so the broker can start tracking the deal immediately.

**Regional lender pipeline automation.** A community bank processes loan applications across multiple branches. Each branch emails completed 1003 forms to a shared inbox. A scheduled job runs this integration against each new PDF, creating Salesforce records automatically. Loan officers see new applications in their queue without manual data entry.

**Vertical SaaS for mortgage servicing.** A software company builds workflow tools for mortgage servicers. They embed Sensible extraction into their document intake pipeline and use the Salesforce integration to sync loan data with their customers' CRMs. Each customer's Salesforce org gets a `Loan_Application__c` record whenever a new 1003 is processed.

## Prerequisite: Add the 1003 document type in Sensible

Take the following steps to clone the pre-built 1003 document type into your Sensible account:

1. Log in to [app.sensible.so](https://app.sensible.so).
2. Click the **Template Library** tab.
3. Search for **uniform residential loan application**.
4. Click the document type, then click **Clone to Account**.
5. Test it on the **Extract** tab using `loan_sample.pdf` from this repo.

The `uniform_residential_loan_applications` document type includes pre-built extraction configs that handle standard 1003 fields like borrower name, loan amount, loan type, property address, and income.

## Prerequisite: Create the custom object in Salesforce

Take the following steps to create the `Loan_Application__c` custom object and its fields in your Salesforce org:

1. Open Salesforce Setup (gear icon > **Setup**).
2. In the left sidebar, navigate to **Object Manager**.
3. Click **Create** > **Custom Object**.
4. Set the following values:
   - **Label**: `Loan Application`
   - **Plural Label**: `Loan Applications`
   - **Object Name**: `Loan_Application`
   - **Record Name**: `Name` (type: **Text**)
5. Click **Save**.
6. In the `Loan_Application__c` object, navigate to **Fields & Relationships**.
7. Create each of the following custom fields:

| **Label** | **Field Name** | **Data Type** | **Notes** |
|---|---|---|---|
| Loan Amount | `Loan_Amount__c` | Currency | |
| Loan Type | `Loan_Type__c` | Picklist | Values: `Conventional`, `FHA`, `VA`, `USDA` |
| Loan Purpose | `Loan_Purpose__c` | Picklist | Values: `Purchase`, `Refinance`, `Cash-out Refinance` |
| Property Address | `Property_Address__c` | Text Area (Long) | |
| Annual Income | `Annual_Income__c` | Currency | |
| Application Date | `Application_Date__c` | Date | |

> You can add more fields to the custom object to capture additional data from the 1003. Sensible's `uniform_residential_loan_applications` document type extracts many more fields than this tutorial maps. See the document type in Sensible to browse all available fields, then add matching custom fields in Salesforce and update the record dict in `loan_to_salesforce.py`.

> If your org uses Salesforce Financial Services Cloud (FSC), you may already have loan-related objects like `LoanApplicationLiability` or `ResidentialLoanApplication`. You can map Sensible fields to those objects instead of creating `Loan_Application__c`. Adjust the field mapping in `loan_to_salesforce.py` to match your FSC schema.

## Prerequisite: Install Python prerequisites

Take the following steps to set up your local environment:

1. Clone the repository:

   ```bash
   git clone https://github.com/sensible-hq/sensible-salesforce-py.git
   cd sensible-salesforce-py
   ```

2. Install the dependencies:

   ```bash
   pip install sensible-sdk simple-salesforce
   ```

3. Set your environment variables:

   ```bash
   export SENSIBLE_API_KEY="your-sensible-api-key"
   export SF_USERNAME="your-salesforce-username"
   export SF_PASSWORD="your-salesforce-password"
   export SF_SECURITY_TOKEN="your-salesforce-security-token"
   ```

   | Variable | Where to find it |
   |---|---|
   | `SENSIBLE_API_KEY` | [Sensible account page](https://app.sensible.so/account) |
   | `SF_USERNAME` | Your Salesforce login email |
   | `SF_PASSWORD` | Your Salesforce login password |
   | `SF_SECURITY_TOKEN` | Salesforce: **Profile** > **Settings** > **Reset My Security Token** |

4. Place your 1003 PDF in the repo directory as `loan_sample.pdf`. You can use any Uniform Residential Loan Application form.

## Verify your connection

Run the setup verifier to confirm that Salesforce is configured correctly:

```bash
python salesforce-setup.py
```

Expected output:

```
Connecting to Salesforce...
  ✓ Connected. Instance: yourinstance.salesforce.com

Checking for Loan_Application__c object and fields...
  ✓ Loan_Application__c found with all expected fields:
    • Annual_Income__c
    • Application_Date__c
    • Loan_Amount__c
    • Loan_Purpose__c
    • Loan_Type__c
    • Property_Address__c

Setup verified. Ready to run loan_to_salesforce.py.
```

If the verifier reports missing fields, add them in Salesforce Setup > Object Manager > Loan_Application__c > Fields & Relationships.

## Run the integration

Run the main script:

```bash
python loan_to_salesforce.py
```

The script extracts data from `loan_sample.pdf`, authenticates with Salesforce, and creates a `Loan_Application__c` record.

## Expected output

```
[1/3] Extracting 1003 with Sensible ...
  ✓ Borrower:  Jane Smith
  ✓ Loan:      Conventional / Purchase
  ✓ Amount:    450000.0
  ✓ Property:  742 Evergreen Terrace, Springfield, IL 62701

[2/3] Authenticating with Salesforce ...
  ✓ Connected. Instance: yourinstance.salesforce.com

[3/3] Creating Loan_Application__c record ...

============================================================
  ✓ Loan_Application__c record created.
    ID:       a00Hs00000AbCdEFAZ
    Borrower: Jane Smith
    Amount:   450000.0
    View:     https://yourinstance.salesforce.com/lightning/r/Loan_Application__c/a00Hs00000AbCdEFAZ/view
============================================================
```

## Field mapping

The script maps Sensible extraction fields to Salesforce custom object fields:

| Salesforce Field | Type | Sensible Field | Notes |
|---|---|---|---|
| `Name` (standard) | Text | `borrower_name` | Record name field |
| `Loan_Amount__c` | Currency | `loan_amount` | |
| `Loan_Type__c` | Picklist | `loan_type` | Values: Conventional, FHA, VA, USDA |
| `Loan_Purpose__c` | Picklist | `loan_purpose` | Values: Purchase, Refinance, Cash-out Refinance |
| `Property_Address__c` | Text Area | `property_street` + `property_city` + `property_state` + `property_zip` | Concatenated into a single string |
| `Annual_Income__c` | Currency | `annual_income` | |
| `Application_Date__c` | Date | `application_date` | |

## Scaling options

This proof of concept processes one PDF at a time. Here are ways to extend it:

- **Batch processing.** Loop over a directory of PDFs and create a Salesforce record for each one. Add deduplication logic (see the `PRODUCTION:` comment in `loan_to_salesforce.py`) to avoid creating duplicate records when reprocessing files.
- **Email-triggered extraction.** Configure Sensible's email extraction to receive 1003 PDFs at a dedicated email address. Sensible extracts the data and sends the parsed result to a webhook endpoint. Your server receives the webhook payload and creates the Salesforce record without any local file handling. See [Getting started with email](https://docs.sensible.so/docs/getting-started-email).
- **Other document types.** Sensible supports many document types beyond the 1003. You can use the same pattern to extract data from pay stubs, tax returns, closing disclosures, or any other document type and push the results into Salesforce.

## Production considerations

The `PRODUCTION:` comments throughout the codebase flag what to change before deploying. Key areas:

- **Auth flow.** Switch from username-password-token to OAuth 2.0 JWT Bearer flow. See `sf_auth.py`.
- **Credential storage.** Move credentials from environment variables to a secrets manager (AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault). See `sf_auth.py`.
- **Deduplication.** Query for existing records before creating new ones to avoid duplicates from reprocessing. See `loan_to_salesforce.py`.
- **Error handling.** Add retry logic, structured logging, and alerting for failed extractions or Salesforce API errors.
- **Sandbox vs. production.** The auth helper defaults to Salesforce sandbox (`domain="test"`). Set `SF_DOMAIN=login` for production orgs. See `sf_auth.py`.
