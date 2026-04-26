# My GCP Chatbot Project

A chatbot using Vertex AI Gemini with conversation history saved to a local JSON file. Available as both a CLI application and a React web app.

## Features

- **Vertex AI Integration**: Uses the current `google-genai` SDK with Vertex AI
- **Conversation History**: Automatically saves and loads conversation history from `conversation_history.json`
- **Context Awareness**: Maintains full conversation context for the AI model
- **Multiple Interfaces**: CLI and React web app
- **REST API**: FastAPI backend for web integration

## Prerequisites

- Python 3.10+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) - Fast Python package manager
- Google Cloud project with Vertex AI API enabled
- Authentication credentials (Application Default Credentials or API key)

## Setup

### 1. Install Backend Dependencies

```bash
uv sync
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 3. Configure Authentication

Copy the example environment file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

#### Option A: Application Default Credentials (ADC)

```env
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=global
GOOGLE_GENAI_USE_VERTEXAI=true
```

Then authenticate with:
```bash
gcloud auth application-default login
```

#### Option B: API Key (Express Mode)

```env
GOOGLE_API_KEY=your-api-key
GOOGLE_GENAI_USE_VERTEXAI=true
```

## Usage

### CLI Application

Run the chatbot with UV:

```bash
uv run python chatbot.py
```

**Commands:**
- Type your message and press Enter to chat
- Type `clear` to reset conversation history
- Type `quit`, `exit`, or `bye` to end the conversation
- Press Ctrl+C to interrupt (history is saved automatically)

### Web Application

Start the FastAPI backend:

```bash
uv run uvicorn backend:app --reload
```

Start the React frontend (in a new terminal):

```bash
cd frontend
npm run dev
```

Open http://localhost:3000 in your browser.

## API Endpoints

The FastAPI backend provides the following endpoints:

- `GET /` - API root
- `GET /api/history` - Get conversation history
- `DELETE /api/history` - Clear conversation history
- `POST /api/chat` - Send a message and get AI response

## Files

- `chatbot.py` - CLI chatbot application
- `backend.py` - FastAPI backend server
- `frontend/` - React web application
- `conversation_history.json` - Auto-generated file storing conversation history
- `pyproject.toml` - Project dependencies and configuration

## Model

Uses `gemini-3-flash-preview` for fast, balanced performance. To change the model, edit the `MODEL` constant in `chatbot.py` or `backend.py`.

Available models:
- `gemini-3.1-pro-preview` - Complex reasoning, coding, research (1M tokens)
- `gemini-3-flash-preview` - Fast, balanced performance, multimodal (1M tokens)
- `gemini-3.1-flash-lite-preview` - Cost-efficient, fastest performance

## Troubleshooting

**Error: Could not initialize client**
- Verify your environment variables are set correctly
- Ensure you have authenticated with `gcloud auth application-default login`
- Check that your Google Cloud project has Vertex AI API enabled

**Permission denied**
- Ensure your account has the appropriate Vertex AI permissions
- Verify the project ID is correct

**Module not found**
- Run `uv sync` to install backend dependencies
- Run `cd frontend && npm install` to install frontend dependencies
- Ensure you're using Python 3.10 or later

**Frontend not connecting to backend**
- Ensure the FastAPI backend is running on http://localhost:8000
- Check the browser console for CORS errors
- Verify the proxy configuration in `frontend/vite.config.ts`

## Cloud Run Deployment

### Deploy Both Backend and Frontend to Cloud Run

1. Set your Google Cloud project:
```bash
gcloud config set project YOUR_PROJECT_ID
```

2. Run the deployment script:
```bash
./deploy.sh
```

The script will:
- Enable required APIs (Cloud Build, Cloud Run, Artifact Registry)
- Build and deploy the backend FastAPI service
- Build and deploy the frontend React service (with nginx)
- Automatically configure the frontend to use the backend URL
- Return both service URLs

3. Set additional environment variables on backend:
```bash
gcloud run services update my-gcpchatbot-backend \
  --region=us-central1 \
  --set-env-vars=GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,GOOGLE_CLOUD_LOCATION=global
```

### Deploy Backend Only

If you only want to deploy the backend:
```bash
gcloud builds submit --tag gcr.io/$PROJECT_ID/my-gcpchatbot-backend
gcloud run deploy my-gcpchatbot-backend \
  --image=gcr.io/$PROJECT_ID/my-gcpchatbot-backend \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated
```

### Deploy Frontend Separately

If you want to deploy the frontend separately to a different service:

1. Build the frontend image with the backend URL:
```bash
cd frontend
gcloud builds submit --tag gcr.io/$PROJECT_ID/my-gcpchatbot-frontend \
  --build-arg VITE_API_URL=https://YOUR_BACKEND_URL
cd ..
```

2. Deploy to Cloud Run:
```bash
gcloud run deploy my-gcpchatbot-frontend \
  --image=gcr.io/$PROJECT_ID/my-gcpchatbot-frontend \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated
```

### Alternative Frontend Deployment Options

Option 1: Cloud Storage + Cloud CDN
```bash
cd frontend
npm run build
gsutil rsync -R dist gs://YOUR_BUCKET_NAME
```

Option 2: Firebase Hosting
```bash
cd frontend
npm run build
firebase deploy
```

Option 3: Any static hosting service (Vercel, Netlify, etc.)

### Configure Frontend for Production (Manual)

Update `frontend/.env.production` with your backend URL:
```env
VITE_API_URL=https://YOUR_BACKEND_URL
```

Then rebuild and deploy.
