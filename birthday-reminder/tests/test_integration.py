import pytest
from fastapi.testclient import TestClient
import os
from datetime import datetime, timedelta
from unittest.mock import patch
import json

# Ensure the app can be imported
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Set a dummy API_KEY for testing purposes
os.environ["API_KEY"] = "test-key"

from main import app
from google_contacts import find_contact_by_phone

# Mark all tests in this file as integration tests
pytestmark = pytest.mark.integration

# Build absolute path to the token.json file for the skip condition
TOKEN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "token.json")

@pytest.mark.skipif(not os.path.exists(TOKEN_PATH), reason="Google API token not found. Run seed_test_data.py first.")
def test_check_birthdays_with_live_data():
    client = TestClient(app)
    """Tests the /check-birthdays endpoint with live, seeded data."""
    FROZEN_DATE = datetime(2025, 9, 13)

    with patch('google_contacts.datetime') as mock_date:
        mock_date.now.return_value = FROZEN_DATE
        mock_date.side_effect = lambda *args, **kw: datetime(*args, **kw)

        response = client.get("/check-birthdays", headers={"Authorization": "Bearer test-key"})
        assert response.status_code == 200
        
        birthdays = response.json().get("birthdays", [])

        # Based on seed_test_data.py, we expect 2 birthdays in the next 7 days (today and in 3 days)
        # The muted contact should be excluded.
        assert len(birthdays) == 2

        # Sort by days until birthday to have a deterministic order
        birthdays.sort(key=lambda x: x['days-until-birthday'])

        assert birthdays[0]["name"] == "Test Birthday Today"
        assert birthdays[0]["days-until-birthday"] == 0
        
        assert birthdays[1]["name"] == "Test Birthday in 3 Days"
        assert birthdays[1]["days-until-birthday"] == 3

@pytest.mark.skipif(not os.path.exists(TOKEN_PATH), reason="Google API token not found. Run seed_test_data.py first.")
def test_toggle_mute_integration():
    """This test performs a live toggle mute operation on the seeded contact."""
    test_contact_phone_number = "+49123456789"

    # 1. Find the initial state of the contact
    initial_contacts = find_contact_by_phone(test_contact_phone_number)
    if not initial_contacts:
        pytest.fail(f"Test contact with phone number {test_contact_phone_number} not found. Did you run the seed script?")
    
    initial_contact = initial_contacts[0]
    initial_biography = initial_contact.get("biographies", [{}])[0].get("value", "")
    is_initially_muted = "birthday muted" in initial_biography.lower()

    # 2. Call the endpoint to toggle the state
    client = TestClient(app)
    response = client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": test_contact_phone_number}
    )
    assert response.status_code == 200
    
    # 3. Verify the change by re-fetching the contact
    intermediate_contacts = find_contact_by_phone(test_contact_phone_number)
    intermediate_biography = intermediate_contacts[0].get("biographies", [{}])[0].get("value", "")
    is_intermediately_muted = "birthday muted" in intermediate_biography.lower()
    assert is_intermediately_muted != is_initially_muted

    # 4. Toggle back to the original state to ensure idempotency
    client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": test_contact_phone_number}
    )