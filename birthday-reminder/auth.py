import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/contacts"]

# Build absolute paths to the credential files, assuming they are in the same directory as this script.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, "token.json")
CREDS_PATH = os.path.join(BASE_DIR, "credentials.json")

def main():
    """Shows basic usage of the People API.
    Prints the name of the first 10 connections.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDS_PATH, SCOPES
            )
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open(TOKEN_PATH, "w") as token:
            token_content = creds.to_json()
            token.write(token_content)
            print("\n" + "-"*80)
            print("Authentication successful. You can now start the server locally.")
            print("A `token.json` file has been created with your credentials.")
            print("\nFor deployment, copy the entire content of `token.json` and set it as the")
            print("'GOOGLE_TOKEN_JSON' environment variable in your Cloud Run service.")
            print("-"*80 + "\n")
    
    print("Authentication successful. You can now start the server.")
    print("A `token.json` file has been created with your credentials.")


if __name__ == "__main__":
    main()
