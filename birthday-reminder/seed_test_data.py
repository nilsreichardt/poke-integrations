from datetime import datetime, timedelta
import google_contacts

TEST_CONTACT_IDENTIFIER = "Created by Birthday Reminder Test Suite"

def get_test_contacts(today):
    return [
        {
            "names": [{"givenName": "Test", "familyName": "Birthday Today"}],
            "phoneNumbers": [{"value": "+10000000001"}],
            "birthdays": [{"date": {"month": today.month, "day": today.day}}],
            "biographies": [{"value": TEST_CONTACT_IDENTIFIER}]
        },
        {
            "names": [{"givenName": "Test", "familyName": "Birthday in 3 Days"}],
            "phoneNumbers": [{"value": "+10000000002"}],
            "birthdays": [{"date": {"month": (today + timedelta(days=3)).month, "day": (today + timedelta(days=3)).day}}],
            "biographies": [{"value": TEST_CONTACT_IDENTIFIER}]
        },
        {
            "names": [{"givenName": "Test", "familyName": "Birthday in 10 Days"}],
            "phoneNumbers": [{"value": "+10000000003"}],
            "birthdays": [{"date": {"month": (today + timedelta(days=10)).month, "day": (today + timedelta(days=10)).day}}],
            "biographies": [{"value": TEST_CONTACT_IDENTIFIER}]
        },
        {
            "names": [{"givenName": "Test", "familyName": "Muted Birthday"}],
            "phoneNumbers": [{"value": "+10000000004"}],
            "birthdays": [{"date": {"month": today.month, "day": today.day}}],
            "biographies": [{"value": f"{TEST_CONTACT_IDENTIFIER}\nBirthday Muted"}]
        },
        {
            "names": [{"givenName": "Test", "familyName": "No Birthday"}],
            "phoneNumbers": [{"value": "+10000000005"}],
            "biographies": [{"value": TEST_CONTACT_IDENTIFIER}]
        },
        {
            "names": [{"givenName": "Test", "familyName": "Toggle Mute"}],
            "phoneNumbers": [{"value": "+49123456789"}],
            "biographies": [{"value": TEST_CONTACT_IDENTIFIER}]
        }
    ]

def main():
    print("Seeding test data for integration tests...")

    today = datetime.now().date()
    test_contacts = get_test_contacts(today)
    for contact_data in test_contacts:
        try:
            created_contact = google_contacts.create_contact(contact_data)
            name = created_contact.get("names", [{}])[0].get("displayName", "Unknown")
            print(f"Created contact: {name}")
        except Exception as e:
            name = contact_data.get("names", [{}])[0].get("displayName", "Unknown")
            print(f"Failed to create contact {name}: {e}")

    print("\nSeeding complete. You can now run the integration tests.")

if __name__ == "__main__":
    main()
