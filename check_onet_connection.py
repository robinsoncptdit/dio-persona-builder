#!/usr/bin/env python3
"""Check that the O*NET Web Services API accepts the credentials in .env.

Run from the project root:  venv/bin/python check_onet_connection.py

Credentials come from ONET_USERNAME / ONET_PASSWORD (via .env), never from this
file. TLS verification is on. Prints only status codes and response key names.
"""

import requests

from diocesan_persona_builder.core.config import load_settings

settings = load_settings()
base_url = settings.api_config.base_url

test_endpoints = [
    f"{base_url}/online/occupations/43-6014.00",  # Basic occupation info
    f"{base_url}/online/occupations",             # List occupations
]

print("Testing O*NET API connection...")
print(f"Base URL: {base_url}")
print("=" * 50)

session = requests.Session()
session.auth = settings.credentials.auth_tuple
session.headers.update({
    "Accept": "application/json",
    "User-Agent": "diocesan-persona-builder-check/0.1.0",
})

failures = 0
for url in test_endpoints:
    print(f"\nTesting: {url}")
    try:
        response = session.get(url, timeout=10)
    except requests.RequestException as e:
        failures += 1
        print(f"Exception: {type(e).__name__}: {e}")
        continue

    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Success! Response keys: {sorted(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
    else:
        failures += 1
        print(f"Error body: {response.text[:200]}")

print("\n" + "=" * 50)
print("Test complete." if not failures else f"Test complete with {failures} failure(s).")
raise SystemExit(1 if failures else 0)
