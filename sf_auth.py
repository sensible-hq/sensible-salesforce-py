"""
Shared Salesforce auth helper.

Environment variables:
  Required: SF_USERNAME, SF_PASSWORD, SF_SECURITY_TOKEN
  Optional: SF_DOMAIN — login domain (default: "test" for sandbox)

--- PRODUCTION NOTES ---
This module uses the username-password-security_token flow, which is suitable
for local development. For production deployments:

1. CREDENTIALS: Load credentials from a secrets manager (AWS Secrets Manager,
   GCP Secret Manager, HashiCorp Vault) rather than plain environment variables.

2. AUTH FLOW: Salesforce recommends OAuth 2.0 for production. Options:
   - JWT Bearer: no user interaction, ideal for automation. Requires an X.509
     certificate registered with the Connected App.
   - Web Server flow: browser-based OAuth, suitable for web apps.
   - Named Credentials: store credentials inside Salesforce and reference them
     from external services.

3. IP RESTRICTIONS: Salesforce may block the username-password flow depending
   on your Connected App's IP Relaxation setting. Check Setup > Connected Apps
   if you see LOGIN_MUST_USE_SECURITY_TOKEN errors.

4. SANDBOX VS PRODUCTION: This module defaults to domain="test" (sandbox).
   Set SF_DOMAIN=login for production orgs, or omit SF_DOMAIN entirely
   (simple_salesforce defaults to production when domain is not specified).
"""

import os

from simple_salesforce import Salesforce

_DOMAIN = os.environ.get("SF_DOMAIN", "test")


def get_sf_client() -> Salesforce:
    """Return an authenticated Salesforce client.

    Reads SF_USERNAME, SF_PASSWORD, and SF_SECURITY_TOKEN from the environment.
    Raises KeyError if any required env var is missing.
    Defaults to sandbox (domain='test'). Override with SF_DOMAIN env var.
    """
    return Salesforce(
        username=os.environ["SF_USERNAME"],
        password=os.environ["SF_PASSWORD"],
        security_token=os.environ["SF_SECURITY_TOKEN"],
        # PRODUCTION: Change domain to "login" for production Salesforce orgs,
        # or set the SF_DOMAIN environment variable.
        domain=_DOMAIN,
    )
