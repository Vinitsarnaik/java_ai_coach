# Java AI Coach

Java AI Coach is a web application for learning Java with an AI assistant. Users can create focused chat spaces, upload PDF study material, ask questions, listen to answers, and download conversations as PDFs.

This is a standalone portfolio copy of a collaborative final-year project. The original collaboration repository is [S2P-AI-Labs/java_ai_coach](https://github.com/S2P-AI-Labs/java_ai_coach).

## Features

- User registration and login with JWT-based authentication.
- Create and manage chat spaces for different topics.
- Upload and manage PDF reference documents for a chat space.
- Retrieve relevant document content using vector search and stream AI responses.
- Save and revisit conversation history.
- Listen to responses with browser text-to-speech and export conversations as PDFs.

## Recorded project demo

[Download or open the 39-second Java AI Coach walkthrough (MP4)](https://raw.githubusercontent.com/Vinitsarnaik/java_ai_coach/refs/heads/interview-copy/media/java-ai-coach-walkthrough.mp4).

GitHub may not preview the 41.5 MB file in its repository viewer. Use the direct link above to download or open the recording in a video player.

The recording shows a sample prompt asking for a point-wise explanation of Java's five principles with code. The assistant presents an answer about the SOLID principles with definitions and Java code examples. The chat screen also shows the conversation view and its PDF download control.

This is a recorded example of the interface and output, not a hosted live demo. Live AI responses require the backend services and an active Mistral API quota.

## Technology

- **Frontend:** React, Vite, React Bootstrap, Sass
- **Backend:** Python, FastAPI
- **Database:** MongoDB
- **Retrieval:** Pinecone vector database
- **AI:** Mistral models for embeddings and chat responses

## Requirements

- Python 3.11
- Node.js and npm
- MongoDB, locally or through a hosted MongoDB service
- Pinecone account and index
- Mistral API key with available API quota/credits

Mistral API access is separate from using the Mistral chat website. If the account has no API credits or quota, embedding and chat requests will fail.

## Configuration

1. Copy `.env.example` to `.env` in the repository root.
2. Set the values for your own MongoDB, Mistral, Pinecone, and JWT configuration.
3. Use a unique, strong `JWT_SECRET`. Do not use the example placeholder.
4. Keep `.env` private; it is excluded by `.gitignore`. Never commit or share API keys.

Important settings:

| Variable | Purpose |
| --- | --- |
| `MONGODB_URL` | MongoDB connection URL |
| `DB` | MongoDB database name |
| `MISTRAL_API_KEY` | Mistral API key |
| `MISTRAL_MODEL` | Supported Mistral chat model identifier |
| `MISTRAL_EMBED_MODEL` | Supported Mistral embedding model identifier |
| `PINECONE_API_KEY` | Pinecone API key |
| `PINECONE_ENV` | Pinecone environment configured for the account |
| `PINECONE_INDEX` | Pinecone index name |
| `PINECONE_TEXT_FIELD` | Metadata field used for stored document text |
| `JWT_SECRET` | Unique secret used to sign access tokens |
| `JWT_ALGO` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token expiry setting |

The Pinecone index dimension must match the embedding model's output dimension. Configure the index for the embedding model you select.

## Run locally

### Backend

From the repository root, create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `.env` before starting the backend:

```powershell
uvicorn app:app --reload --port 9000
```

The FastAPI documentation is available at [http://127.0.0.1:9000/docs](http://127.0.0.1:9000/docs).

### Frontend

Open a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Vite prints the local frontend URL when it starts (normally [http://localhost:5173](http://localhost:5173)).

## Project structure

```text
frontend/   React client and user interface
routers/    FastAPI route definitions
services/   Authentication, chatbot, document, and retrieval logic
models/     API data models and MongoDB document schemas
config/     Database and application configuration
utils/      JWT, document processing, and shared helpers
```

## Validation

The frontend provides `npm run lint` and `npm run build` scripts. There is currently no automated Python or frontend test suite in the repository.

## Security and deployment

This repository is intended as a portfolio and local-development project. Before deploying it publicly, review authentication and authorization, configure CORS for the intended origins, protect uploaded files, and use managed secrets and appropriately restricted database/vector-store credentials.
 