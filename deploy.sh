#!/bin/bash
# Deploy Vertex AI Chatbot to Google Cloud Run

set -e

# Configuration
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
REGION="${REGION:-us-central1}"
BACKEND_SERVICE_NAME="my-gcpchatbot-backend"
FRONTEND_SERVICE_NAME="my-gcpchatbot-frontend"
BACKEND_IMAGE_NAME="my-gcpchatbot-backend"
FRONTEND_IMAGE_NAME="my-gcpchatbot-frontend"
BACKEND_IMAGE_URI="gcr.io/$PROJECT_ID/$BACKEND_IMAGE_NAME"
FRONTEND_IMAGE_URI="gcr.io/$PROJECT_ID/$FRONTEND_IMAGE_NAME"

echo "=== Deploying My GCP Chatbot Project to Cloud Run ==="
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Backend Service: $BACKEND_SERVICE_NAME"
echo "Frontend Service: $FRONTEND_SERVICE_NAME"
echo ""

# Check if gcloud is configured
if [ -z "$PROJECT_ID" ]; then
    echo "Error: gcloud not configured. Run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

# Enable required APIs
echo "Enabling required APIs..."
gcloud services enable cloudbuild.googleapis.com run.googleapis.com artifactregistry.googleapis.com --project=$PROJECT_ID

# Build and push backend Docker image
echo "Building backend Docker image..."
gcloud builds submit --tag $BACKEND_IMAGE_URI --project=$PROJECT_ID

# Deploy backend to Cloud Run
echo "Deploying backend to Cloud Run..."
gcloud run deploy $BACKEND_SERVICE_NAME \
    --image=$BACKEND_IMAGE_URI \
    --platform=managed \
    --region=$REGION \
    --allow-unauthenticated \
    --set-env-vars=GOOGLE_GENAI_USE_VERTEXAI=true \
    --project=$PROJECT_ID

# Set additional environment variables on backend
echo "Setting additional environment variables on backend..."
gcloud run services update $BACKEND_SERVICE_NAME \
  --region=$REGION \
  --set-env-vars=GOOGLE_CLOUD_PROJECT=$PROJECT_ID,GOOGLE_CLOUD_LOCATION=global \
  --project=$PROJECT_ID

# Get backend service URL
BACKEND_URL=$(gcloud run services describe $BACKEND_SERVICE_NAME --region=$REGION --format='value(status.url)' --project=$PROJECT_ID)

echo ""
echo "Backend deployed: $BACKEND_URL"

# Build and push frontend Docker image
echo "Building frontend Docker image..."
cd frontend
gcloud builds submit --config cloudbuild.yaml \
  --substitutions=_VITE_API_URL=$BACKEND_URL,_IMAGE_URI=$FRONTEND_IMAGE_URI \
  --project=$PROJECT_ID
cd ..

# Deploy frontend to Cloud Run
echo "Deploying frontend to Cloud Run..."
gcloud run deploy $FRONTEND_SERVICE_NAME \
    --image=$FRONTEND_IMAGE_URI \
    --platform=managed \
    --region=$REGION \
    --allow-unauthenticated \
    --project=$PROJECT_ID

# Get frontend service URL
FRONTEND_URL=$(gcloud run services describe $FRONTEND_SERVICE_NAME --region=$REGION --format='value(status.url)' --project=$PROJECT_ID)

echo ""
echo "=== Deployment Complete ==="
echo "Backend URL: $BACKEND_URL"
echo "Frontend URL: $FRONTEND_URL"
echo ""
echo "To set additional environment variables on backend, run:"
echo "gcloud run services update $BACKEND_SERVICE_NAME --region=$REGION --set-env-vars=KEY=VALUE"
echo ""
echo "To set additional environment variables on frontend, run:"
echo "gcloud run services update $FRONTEND_SERVICE_NAME --region=$REGION --set-env-vars=KEY=VALUE"
