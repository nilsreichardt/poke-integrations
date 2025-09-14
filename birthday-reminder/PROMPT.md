# Birthday Reminder (MCP Server)

Your task is to build a MCP server that can be used by Poke as an integration to
remind me about birthdays of my friends.

Poke will call the `/check-birthdays` endpoint on a daily basis to check for
birthdays. If there is a birthday today, Poke will construct a message and sends
me a message via iMessage or WhatsApp. This message looks like:

```
❗ Alice Doe has a birthday today ❗
* WhatsApp: https://wa.me/1234567890?text=Haaaaappy%20Birthday%20Alice%20Doe!%20🎉🎉
* SMS (or iMessage): sms:1234567890?body=Haaaaappy%20Birthday%20Alice%20Doe!%20🎉🎉

Also, keep in the following birthdays:
* Bob Doe has a birthday in 7 days!
```

Constructing the message above is not part of the server. It is just an example.
This will Poke do.

## Routes

### `/check-birthdays`

Fetches the birthdays from Google Contacts and returns a list of all birthdays that are due today or in the
next 7 days.

Only returns the contacts that have not been muted. They are muted, if in the notes of the contact there is a string "Birthday Muted" (case-insensitive and contains).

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
        },
        {
            "name": "Bob Doe",
            "days-until-birthday": 7,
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

### `/toggle-mute`

Toggles the mute state of a contact. Removes or adds the string "Birthday Muted"
to the notes of the contact.

The phone number should be passed as a query parameter or as a body parameter
(depending on whats the standard for MCP servers).

You have to find the contact by the phone number and toggle the mute state.

```json
{
    "status": "muted" | "unmuted" | "error",
    "error": "There are multiple contacts with this phone number" | "Contact not found" | "Unknown error" // only if status is "error"
}
```

## Security

The server should be protected by an API key. This API key should be passed as a
header to the server (Authorization: Bearer <API_KEY>). The API key should be
stored in a environment variable.

## Google Cloud Run

The server should be deployed to Google Cloud Run.

## Google Contacts API

The Google Contacts API should be used to fetch the contacts and edit the notes
of the contact (mute/unmute contacts). Also help me, to set up the
authentication for the Google Contacts API.

## MCP Server

The server should be a MCP server. It should be able to handle the routes above.

Use Python as the programming language.

## Documentation

Write a beautiful `README.md` so that also other people can understand how to
use the server.

Therefore, also write maintainable code & easy to read code.

## Tests

Ideally, also write tests (unit tests and integration tests). Unit tests to test
the functionality of the server and integration tests to test the server as a
whole, especially the Google Contacts API. Make sure that the unit tests are
running (for the integration tests, we try to run them later.). Please also
document how to set up the tests in the `README.md`.

## Deployment

Create a `.deploy.sh` script that deploys the Cloud Run service using the Google
Cloud CLI. Don't store secrets in files on the server side. Instead, keep them
as environment variables. But don't use Google Cloud Secrets since this product
is a bit too expensive. Rewrite, the code if `token.json` is currently only read
from the file.

## CI/CD

Setup CI/CD Pipeline with GitHub Actions. Create:
* `main.yml`: Deploys the service via `.deploy.sh`. You can get the secrets from GitHub Secrets `GOOGLE_TOKEN_PROD_KEY`
* `pull_request.yml`: Checks for lint & ensures that the tests are passing. For integration tests, you can get the secret from GitHub Secrets `GOOGLE_TOKEN_DEV_KEY`