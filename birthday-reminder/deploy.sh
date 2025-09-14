#!/bin/bash

# This script deploys the Birthday Reminder service to Google Cloud Run.

# --- Configuration ---
# Set your Google Cloud project ID and region here, or leave them empty to be prompted.
GCP_PROJECT_ID="..."
GCP_REGION="europe-west1"

# --- Script ---
set -e # Exit immediately if a command exits with a non-zero status.

# 1. Get Project ID
if [ -z "$GCP_PROJECT_ID" ]; then
  read -p "Enter your Google Cloud Project ID: " GCP_PROJECT_ID
fi
if [ -z "$GCP_PROJECT_ID" ]; then
  echo "Error: Google Cloud Project ID is required." >&2
  exit 1
fi

# 2. Get Region
if [ -z "$GCP_REGION" ]; then
  read -p "Enter the region for the Cloud Run service (e.g., us-central1): " GCP_REGION
fi
if [ -z "$GCP_REGION" ]; then
  echo "Error: Region is required." >&2
  exit 1
fi

# 3. Read API_KEY from .env file
if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs)
  if [ -z "$API_KEY" ]; then
    echo "Error: API_KEY not found in .env file." >&2
    exit 1
  fi
else
  echo "Error: .env file not found." >&2
  exit 1
fi

# 4. Read Google Credentials from token.json
if [ -f "token.json" ]; then
  GOOGLE_TOKENJSON=$(jq -c . token.json)
  if [ -z "$GOOGLE_TOKENJSON" ]; then
    echo "Error: token.json is empty or invalid." >&2
    exit 1
  fi
else
  echo "Error: token.json file not found." >&2
  exit 1
fi

SERVICE_NAME="birthday-reminder"
IMAGE_TAG="gcr.io/${GCP_PROJECT_ID}/${SERVICE_NAME}"

# 5. Configure gcloud CLI
echo "Configuring gcloud CLI..."
gcloud config set project $GCP_PROJECT_ID
gcloud config set run/region $GCP_REGION

# 6. Enable required services
echo "Enabling required Google Cloud services..."
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com

# 7. Build the Docker image
echo "Building the Docker image with Cloud Build..."
gcloud builds submit --tag $IMAGE_TAG

# 8. Deploy to Cloud Run
echo "Deploying to Cloud Run..."
# Create a temporary file for the environment variables in YAML format
ENV_FILE=$(mktemp)
cat > "$ENV_FILE" << EOL
API_KEY: "${API_KEY}"
GOOGLE_TOKEN_JSON: '${GOOGLE_TOKENJSON}'
EOL

gcloud run deploy $SERVICE_NAME \
  --image $IMAGE_TAG \
  --platform managed \
  --allow-unauthenticated \
  --env-vars-file "$ENV_FILE"

# Clean up the temporary file
rm -f "$ENV_FILE"

echo "Deployment complete!"
URL=$(gcloud run services describe $SERVICE_NAME --platform managed --format 'value(status.url)')
echo "Service URL: $URL"