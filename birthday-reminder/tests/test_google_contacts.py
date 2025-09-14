import pytest
from unittest.mock import patch, MagicMock

# Ensure the app can be imported
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from google_contacts import find_contact_by_phone, _normalize_phone_number


@pytest.mark.parametrize("input_number, expected_normalized_strict, expected_normalized_comparison", [
    ("+49 123 456", "+49123456", "49123456"),
    (" (123) 456-7890 ", "+11234567890", "1234567890"), # Assuming US-like number without country code needs it added or handled
    ("0049-123-456", "+49123456", "49123456"), # Handle leading 00
    ("1234567890", "+1234567890", "1234567890"), # Handle no country code, assuming US
    ("555-1234", "+5551234", "5551234"), # Shorter number, just adds + 
    ("", "", ""),
    (None, "", ""),
])
def test_phone_number_normalization(input_number, expected_normalized_strict, expected_normalized_comparison):
    assert _normalize_phone_number(input_number) == expected_normalized_strict
    assert _normalize_phone_number(input_number, for_comparison=True) == expected_normalized_comparison


@patch('google_contacts.get_credentials')
@patch('google_contacts.build')
def test_find_contact_by_phone_normalized(mock_build, mock_creds):
    mock_service = MagicMock()
    mock_build.return_value = mock_service

    mock_connections = {
        "connections": [
            {
                "resourceName": "people/c1",
                "names": [{"displayName": "Test User 1"}],
                "phoneNumbers": [{"value": "+49 123 456"}] # Stored with spaces
            },
            {
                "resourceName": "people/c2",
                "names": [{"displayName": "Test User 2"}],
                "phoneNumbers": [{"value": "(123) 456-7890"}] # Stored with formatting
            },
            {
                "resourceName": "people/c3",
                "names": [{"displayName": "Test User 3"}],
                "phoneNumbers": [{"value": "+491522334455"}] # Stored strictly
            }
        ]
    }
    mock_service.people().connections().list().execute.return_value = mock_connections

    # Test finding with different formats
    found_contacts_1 = find_contact_by_phone("+49123456") # Exact match
    assert len(found_contacts_1) == 1
    assert found_contacts_1[0]["resourceName"] == "people/c1"

    found_contacts_2 = find_contact_by_phone("1234567890") # Formatted US number
    assert len(found_contacts_2) == 1
    assert found_contacts_2[0]["resourceName"] == "people/c2"

    found_contacts_3 = find_contact_by_phone("491522") # Partial match, integer only
    assert len(found_contacts_3) == 1
    assert found_contacts_3[0]["resourceName"] == "people/c3"

    # Test finding with a number that doesn't exist
    found_contacts_4 = find_contact_by_phone("999999999")
    assert len(found_contacts_4) == 0

    # Test searching with a partial number that matches multiple (should return first found)
    found_contacts_5 = find_contact_by_phone("49")
    assert len(found_contacts_5) == 2 # Should find c1 and c3
    assert found_contacts_5[0]["resourceName"] == "people/c1" # Order depends on API response