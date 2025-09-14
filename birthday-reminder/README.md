# Birthday Reminder (MCP Server)

A server that can be used by Poke as an integration to remind you about your friends' birthdays.

This server provides endpoints to check for upcoming birthdays and to mute or unmute birthday reminders for specific contacts. It uses the Google Contacts API as a data source.

## Features

-   Fetches birthdays from Google Contacts.
-   Provides a list of birthdays happening today or in the next 7 days.
-   Allows muting/unmuting birthday reminders for individual contacts.
-   Secured with an API key.
-   Ready for deployment on Google Cloud Run.

## Endpoints

### `GET /check-birthdays`

Retrieves a list of contacts whose birthdays are today or within the next 7 days. Muted contacts are excluded.

**Response:**

```json
{
    "birthdays": [
        {
            "name": "Alice Doe",
            "days-until-birthday": 0,
            "phone-numbers": [
                {
                    "label": "Mobile",
                    "number": "+1234567890"
                }
            ]
        }
    ]
}
```

### `POST /toggle-mute`

Toggles the mute status of a contact. A contact is muted by adding the text "Birthday Muted" to their notes.

**Request Body:**

```json
{
    "phone_number": "+1234567890"
}
```

**Response:**

```json
{
    "status": "muted"
}
```

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd birthday-reminder
    ```

2.  **Create a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

### Google Contacts API

This server requires access to your Google Contacts. Follow these steps to create the necessary credentials:

1.  **Go to the Google Cloud Console:** [https://console.cloud.google.com/](https://console.cloud.google.com/)
2.  **Create a new project.**
3.  **Enable the "People API":** Go to "APIs & Services" > "Library", search for "Google People API", and enable it.
4.  **Configure the OAuth consent screen:** Go to "APIs & Services" > "OAuth consent screen".
    -   Choose **External** user type.
    -   Fill in the required app information (app name, user support email, developer contact).
    -   On the "Scopes" page, add the `https://www.googleapis.com/auth/contacts` scope.
    -   Add your Google account as a test user.
5.  **Create credentials:**
    -   Go to "APIs & Services" > "Credentials".
    -   Click "Create Credentials" > "OAuth client ID".
    -   Select **Desktop app** as the application type.
    -   Download the JSON file and save it as `credentials.json` in the root of this project.

6.  **Authorize the application:**
    -   Run the authentication script:
        ```bash
        python auth.py
        ```
    -   This will open a browser window. Log in with your Google account and grant the requested permissions.
    -   After successful authorization, a `token.json` file will be created in the project directory. This file contains the refresh token needed for the server to run.

### Environment Variables

Create a `.env` file in the project root and add the following variables:

```
API_KEY=your_secret_api_key
```

Replace `your_secret_api_key` with a secure key of your choice.

## Running the Server

To run the development server:

```bash
uvicorn main:app --reload
```

The server will be available at `http://127.0.0.1:8000`.

## Running Tests

This project uses `pytest` for testing. Tests are separated into two categories: unit tests and integration tests.

-   **Unit Tests:** These tests run quickly and do not require any external services. They mock the Google Contacts API.
-   **Integration Tests:** These tests make live calls to the Google Contacts API and require valid credentials. They are marked with the `integration` marker.

### Running All Tests

```bash
pytest
```

### Running Only Unit Tests

To run only the fast unit tests, you can exclude the integration tests:

```bash
pytest -m "not integration"
```

### Running Only Integration Tests

Integration tests run against a live Google Account and require valid credentials (`credentials.json` and `token.json`).

**Important:** Before running the integration tests, you must seed the test account with dummy data. This script will delete any previously seeded contacts and create a fresh set.

1.  **Seed the data:**
    ```bash
    python seed_test_data.py
    ```

2.  **Run the tests:**
    ```bash
    pytest -m integration
    ```
