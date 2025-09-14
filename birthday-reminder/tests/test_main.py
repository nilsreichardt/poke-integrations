import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
import os

# Set a dummy API_KEY for testing purposes
os.environ["API_KEY"] = "test-key"

from main import app

client = TestClient(app)

@pytest.fixture
def mock_google_contacts():
    with patch("main.get_upcoming_birthdays") as mock_get_birthdays, \
         patch("main.find_contact_by_phone") as mock_find_contact, \
         patch("main.update_contact_biography") as mock_update_biography:
        yield mock_get_birthdays, mock_find_contact, mock_update_biography

def test_check_birthdays_success(mock_google_contacts):
    mock_get_birthdays, _, _ = mock_google_contacts
    mock_birthdays = [
        {
            "name": "Test User",
            "days-until-birthday": 3,
            "phone-numbers": [{"label": "Mobile", "number": "12345"}]
        }
    ]
    mock_get_birthdays.return_value = mock_birthdays

    response = client.get("/check-birthdays", headers={"Authorization": "Bearer test-key"})
    assert response.status_code == 200
    assert response.json() == {"birthdays": mock_birthdays}

def test_check_birthdays_no_auth():
    response = client.get("/check-birthdays")
    assert response.status_code == 401

def test_check_birthdays_wrong_key():
    response = client.get("/check-birthdays", headers={"Authorization": "Bearer wrong-key"})
    assert response.status_code == 401

def test_toggle_mute_mute_contact(mock_google_contacts):
    _, mock_find_contact, mock_update_biography = mock_google_contacts
    
    mock_contact = {
        "resourceName": "people/c123",
        "etag": "some_etag",
        "biographies": [{"value": "Some existing notes."}]
    }
    mock_find_contact.return_value = [mock_contact]

    response = client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": "12345"}
    )

    assert response.status_code == 200
    assert response.json() == {"status": "muted"}
    mock_update_biography.assert_called_once_with(
        "people/c123", "some_etag", "Some existing notes.\nBirthday Muted"
    )

def test_toggle_mute_unmute_contact(mock_google_contacts):
    _, mock_find_contact, mock_update_biography = mock_google_contacts
    
    mock_contact = {
        "resourceName": "people/c123",
        "etag": "some_etag",
        "biographies": [{"value": "Birthday Muted\nSome other notes."}]
    }
    mock_find_contact.return_value = [mock_contact]

    response = client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": "12345"}
    )

    assert response.status_code == 200
    assert response.json() == {"status": "unmuted"}
    # The exact string manipulation might differ, so we check the intent
    called_args, _ = mock_update_biography.call_args
    assert called_args[0] == "people/c123"
    assert "Birthday Muted" not in called_args[2]
    assert "Some other notes" in called_args[2]

def test_toggle_mute_contact_not_found(mock_google_contacts):
    _, mock_find_contact, _ = mock_google_contacts
    mock_find_contact.return_value = []

    response = client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": "12345"}
    )

    assert response.status_code == 200 # The endpoint itself doesn't error out
    assert response.json() == {"status": "error", "error": "Contact not found"}

def test_toggle_mute_multiple_contacts_found(mock_google_contacts):
    _, mock_find_contact, _ = mock_google_contacts
    mock_find_contact.return_value = [{"contact": 1}, {"contact": 2}]

    response = client.post(
        "/toggle-mute",
        headers={"Authorization": "Bearer test-key"},
        json={"phone_number": "12345"}
    )

    assert response.status_code == 200
    assert response.json() == {"status": "error", "error": "There are multiple contacts with this phone number"}