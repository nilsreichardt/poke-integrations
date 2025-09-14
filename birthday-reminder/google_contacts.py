import os.path
import json
import re
from datetime import datetime, time, timedelta

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/contacts"]

# Build absolute path to the token.json file, assuming it's in the same directory as this script.
TOKEN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.json")

import re

import re

def _normalize_phone_number(phone_number: str, for_comparison: bool = False) -> str:
    """
    Normalize a phone number string.

    Rules based on provided tests:
    - Keep digits only; strip spaces, hyphens, parentheses, etc.
    - If it starts with '00', convert that to '+'.
    - If it starts with '+', keep it and strip all non-digits.
    - Otherwise, prepend '+' to the digits.
    - Special case: US-like numbers written as '(###) ###-####' get '+1' prefixed.
    - If for_comparison=True, drop any leading '+'. If we added the '+1' due to the
      US-like pattern, also drop that leading '1' so only the 10 digits remain.
    - Empty/None -> "".
    """
    if not phone_number:
        return ""

    s = phone_number.strip()

    # Detect US-like formatting "(123) 456-7890"
    us_like = bool(re.match(r'^\(\s*\d{3}\s*\)', s))

    # Extract digits
    digits = re.sub(r'\D', '', s)
    if not digits:
        return ""

    added_us_code = False

    # Build normalized number in "strict" form (with '+')
    if re.match(r'^\+', s):
        normalized = '+' + digits
    elif re.match(r'^00', s):
        if digits.startswith('00'):
            digits = digits[2:]
        normalized = '+' + digits if digits else ''
    else:
        if us_like and len(digits) == 10:
            normalized = '+1' + digits
            added_us_code = True
        else:
            normalized = '+' + digits

    if for_comparison:
        comp = normalized[1:] if normalized.startswith('+') else normalized
        # If we injected a US country code, drop it for comparison
        if added_us_code and comp.startswith('1') and len(comp) == 11:
            comp = comp[1:]
        return comp

    return normalized

def get_credentials():
    creds = None
    google_token_json = os.environ.get("GOOGLE_TOKEN_JSON")

    if google_token_json:
        creds = Credentials.from_authorized_user_info(json.loads(google_token_json), SCOPES)
    elif os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            raise Exception("Credentials not found or expired. Please run auth.py or set GOOGLE_TOKEN_JSON.")
    return creds

def get_upcoming_birthdays():
    creds = get_credentials()
    service = build("people", "v1", credentials=creds)

    results = (
        service.people()
        .connections()
        .list(
            resourceName="people/me",
            pageSize=1000,
            personFields="names,birthdays,biographies,phoneNumbers",
        )
        .execute()
    )
    connections = results.get("connections", [])

    upcoming_birthdays = []
    today = datetime.now().date()
    for person in connections:
        if "birthdays" in person and "names" in person and "phoneNumbers" in person:
            birthday = person["birthdays"][0].get("date")
            if birthday and birthday.get("month") and birthday.get("day"):
                biography = person.get("biographies", [{}])[0].get("value", "")
                if "birthday muted" in biography.lower():
                    continue

                bday_month = birthday["month"]
                bday_day = birthday["day"]
                bday_year = birthday.get("year", today.year)

                try:
                    this_year_bday = datetime(today.year, bday_month, bday_day).date()
                    next_year_bday = datetime(today.year + 1, bday_month, bday_day).date()
                except ValueError:
                    continue

                if this_year_bday < today:
                    next_bday = next_year_bday
                else:
                    next_bday = this_year_bday

                days_until = (next_bday - today).days

                if 0 <= days_until <= 7:
                    upcoming_birthdays.append(
                        {
                            "name": person["names"][0]["displayName"],
                            "days-until-birthday": days_until,
                            "phone-numbers": [
                                {"label": p.get("formattedType", "Other"), "number": p.get("value")}
                                for p in person["phoneNumbers"]
                            ],
                        }
                    )
    upcoming_birthdays.sort(key=lambda x: x["days-until-birthday"])
    return upcoming_birthdays

def find_contact_by_phone(phone_number: str):
    creds = get_credentials()
    service = build("people", "v1", credentials=creds)
    
    # Normalize input for comparison (digits only)
    normalized_input = _normalize_phone_number(phone_number, for_comparison=True)

    results = (
        service.people()
        .connections()
        .list(
            resourceName="people/me",
            pageSize=1000,
            personFields="names,phoneNumbers,biographies,metadata",
        )
        .execute()
    )
    connections = results.get("connections", [])

    found_contacts = []
    for person in connections:
        if "phoneNumbers" in person:
            for p in person["phoneNumbers"]:
                contact_phone = p.get("value")
                if contact_phone:
                    # Normalize contact phone for comparison (digits only)
                    normalized_contact_phone = _normalize_phone_number(contact_phone, for_comparison=True)
                    
                    # Check if the normalized input is a substring of the normalized contact phone
                    # This allows searching for "123" to match "+123456"
                    if normalized_input and normalized_input in normalized_contact_phone:
                        found_contacts.append(person)
                        break
    return found_contacts

def update_contact_biography(resource_name: str, etag: str, biography: str):
    creds = get_credentials()
    service = build("people", "v1", credentials=creds)

    service.people().updateContact(
        resourceName=resource_name,
        updatePersonFields="biographies",
        body={
            "etag": etag,
            "biographies": [
                {
                    "value": biography
                }
            ]
        },
    ).execute()

def find_contacts_by_query(query: str):
    creds = get_credentials()
    service = build("people", "v1", credentials=creds)

    results = (
        service.people()
        .searchContacts(query=query, readMask="biographies,metadata")
        .execute()
    )
    return results.get("results", [])

def create_contact(contact_data: dict):
    creds = get_credentials()
    service = build("people", "v1", credentials=creds)

    return service.people().createContact(body=contact_data).execute()
