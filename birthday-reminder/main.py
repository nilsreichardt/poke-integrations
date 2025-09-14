import os
from fastapi import FastAPI, Depends, HTTPException, status, Request
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

app = FastAPI()

# Dependency to check for API key
async def verify_api_key(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization header",
        )
    try:
        scheme, token = auth_header.split()
        if scheme.lower() != "bearer" or token != API_KEY:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API Key",
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authorization header format",
        )
    return True

@app.get("/")
def read_root():
    return {"message": "Birthday Reminder server is running."}

from google_contacts import get_upcoming_birthdays, find_contact_by_phone, update_contact_biography

@app.get("/check-birthdays", dependencies=[Depends(verify_api_key)])
def check_birthdays():
    try:
        birthdays = get_upcoming_birthdays()
        return {"birthdays": birthdays}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {e}",
        )

class ToggleMuteRequest(BaseModel):
    phone_number: str

@app.post("/toggle-mute", dependencies=[Depends(verify_api_key)])
def toggle_mute(request: ToggleMuteRequest):
    try:
        contacts = find_contact_by_phone(request.phone_number)

        if not contacts:
            return {"status": "error", "error": "Contact not found"}
        
        if len(contacts) > 1:
            return {"status": "error", "error": "There are multiple contacts with this phone number"}

        contact = contacts[0]
        resource_name = contact["resourceName"]
        etag = contact["etag"]
        biography = contact.get("biographies", [{}])[0].get("value", "")
        
        mute_string = "Birthday Muted"
        new_status = ""

        if mute_string in biography:
            # Unmute: remove the string
            new_biography = biography.replace(mute_string, "").strip()
            new_status = "unmuted"
        else:
            # Mute: add the string
            new_biography = f"{biography}\n{mute_string}".strip()
            new_status = "muted"
            
        update_contact_biography(resource_name, etag, new_biography)

        return {"status": new_status}

    except Exception as e:
        return {"status": "error", "error": f"An unknown error occurred: {e}"}
