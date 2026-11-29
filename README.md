# JavaAI Coach

## About

JavaAI Coach is an AI-driven educational platform for beginners and intermediate learners to explore Java through interactive conversations, structured explanations, code examples, practice questions, interview preparation, and voice interaction. It combines a Java-focused chat assistant with vector search over reference documents uploaded by the user.

This repository is the standalone portfolio copy of a collaborative final-year project. The original collaboration repository is [S2P-AI-Labs/java_ai_coach](https://github.com/S2P-AI-Labs/java_ai_coach); this portfolio copy is [Vinitsarnaik/java_ai_coach](https://github.com/Vinitsarnaik/java_ai_coach).

## Features

- **Java tutoring chat:** Ask Java-related questions and receive structured explanations, code examples, key points, practice exercises, summaries, and follow-up suggestions.
- **MCQ and quiz generation:** Ask the assistant to generate Java multiple-choice practice questions with answers and explanations.
- **Interview preparation:** Request Java mock-interview questions with expected answer points and code examples where relevant.
- **Learning plans:** Ask for a Java learning path or study plan through the chat.
- **Voice interaction:** Use browser speech recognition for voice input where supported, and browser text-to-speech to listen to responses. A voice preference can be selected in the chat.
- **Document-grounded answers:** Upload PDF study material to a chat space; the backend processes it for semantic retrieval to provide relevant context to questions.
- **Streaming responses:** AI responses are streamed into the chat interface.
- **Accounts and chat spaces:** Register, log in, and organize conversations into separate chat spaces.
- **Conversation history and export:** Revisit saved conversations and download a conversation as a PDF.

MCQs, interview preparation, and learning plans are generated in response to chat prompts; they are not separate quiz, interview-session, or progress-tracking workflows in the UI.

## Project walkthrough

[Open or download the Java AI Coach walkthrough video (MP4)](https://raw.githubusercontent.com/Vinitsarnaik/java_ai_coach/refs/heads/interview-copy/media/java-ai-coach-walkthrough.mp4).

The recording shows a sample prompt requesting a point-wise explanation of five Java principles with code. The assistant responds with definitions and Java examples of the SOLID principles. The chat screen also shows the conversation view and PDF download control.

GitHub may not preview the 41.5 MB video in its repository file viewer. Use the direct link above to open or download it. This is a recording of the project, not a hosted live demo; live AI responses require the backend services and an active Mistral API quota.

## System architecture and AI workflow

```mermaid
flowchart LR
    Browser[React web client] -->|Text or speech input| API[FastAPI backend]
    Browser -->|PDF reference upload| API
    API -->|Parse and chunk documents| Docs[Document processing]
    Docs -->|Create embeddings| MistralEmbed[Mistral embeddings]
    MistralEmbed --> Vectors[(Pinecone)]
    API -->|Retrieve relevant context| Vectors
    API -->|Prompt Java chat model| MistralChat[Mistral chat]
    MistralChat -->|Stream answer| Browser
    Browser -->|Optional speech playback| Speech[Browser text-to-speech]
    API --> Mongo[(MongoDB)]
```

1. A user sends a Java question by text or supported browser speech input.
2. The FastAPI backend looks up relevant chunks from that chat space's Pinecone namespace when reference material is available.
3. Mistral generates a response using the question, recent question context, and retrieved document context.
4. The backend streams the response to the React client and saves the completed exchange in MongoDB.
5. The client can read the response aloud using browser text-to-speech.

Uploaded reference documents are parsed and embedded with a Mistral embedding model before being stored in Pinecone.

## Technology

| Area | Technologies |
| --- | --- |
| Frontend | React, Vite, React Bootstrap, React Markdown, Sass |
| Backend API | Python, FastAPI |
| Data persistence | MongoDB |
| Document retrieval | Pinecone, LangChain |
| AI services | Mistral embeddings and chat models |
| Voice features | Browser Web Speech APIs |

## Run locally

### Prerequisites

- Python 3.11
- Node.js and npm
- MongoDB, locally or through a hosted MongoDB service
- A Pinecone account
- A Mistral API key with available API quota or credits

### 1. Clone the portfolio repository

```bash
git clone https://github.com/Vinitsarnaik/java_ai_coach.git
cd java_ai_coach
```

### 2. Configure the backend

From the repository root, create a virtual environment and install the Python dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS or Linux, activate the environment and copy the example configuration with:

```bash
source .venv/bin/activate
cp .env.example .env
```

Edit `.env` with your own MongoDB, Mistral, Pinecone, and JWT settings before starting the API.

| Variable | Purpose |
| --- | --- |
| `MONGODB_URL` | MongoDB connection URL |
| `DB` | MongoDB database name |
| `MISTRAL_API_KEY` | Mistral API key |
| `MISTRAL_MODEL` | Mistral chat model identifier supported by your account |
| `MISTRAL_EMBED_MODEL` | Mistral embedding model identifier |
| `PINECONE_API_KEY` | Pinecone API key |
| `PINECONE_ENV` | Pinecone environment |
| `PINECONE_INDEX` | Pinecone index name |
| `PINECONE_TEXT_FIELD` | Metadata field used for document text |
| `JWT_SECRET` | Private secret used to sign access tokens |
| `JWT_ALGO` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token expiry setting |

Use a unique, strong value for `JWT_SECRET`. Keep `.env` private and never commit API keys, passwords, or other secrets. The Pinecone index dimension must match the embedding model's output dimension.

Start the backend from the repository root:

```powershell
uvicorn app:app --reload --port 9000
```

FastAPI's interactive API documentation is available at [http://127.0.0.1:9000/docs](http://127.0.0.1:9000/docs).

### 3. Start the frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Vite prints the local frontend URL when it starts (normally [http://localhost:5173](http://localhost:5173)).

## Core modules

| Module | Responsibility |
| --- | --- |
| Authentication | Registration, login, and JWT-based access |
| Chat spaces | Create and manage Java learning conversations |
| AI chat | Java-focused answers, streamed from the backend |
| Voice interaction | Browser speech input and text-to-speech playback |
| Document retrieval | Process reference files, create embeddings, and search with Pinecone |
| Conversation history | Store and retrieve chat exchanges using MongoDB |
| PDF export | Download a conversation from the chat interface |

## Repository layout

```text
frontend/   React client and user interface
routers/    FastAPI route definitions
services/   Authentication, chat, document, and retrieval logic
models/     API models and MongoDB document schemas
config/     Database and application configuration
utils/      JWT, document processing, and shared helpers
media/      Project walkthrough video
```

## Validation

The frontend includes:

```powershell
cd frontend
npm run lint
npm run build
```

There is currently no automated Python or frontend test suite in the repository.

## Notes for a live demo

- Mistral API access is separate from using the Mistral chat website. If the API account has no quota or credits, embedding and chat requests can fail.
- Voice input and playback depend on Web Speech API support and installed voices in the browser.
- The recorded walkthrough demonstrates the interface and one example response; it does not guarantee that external AI services are currently available.

## Future enhancements

The following are possible future improvements and are not currently implemented as dedicated application workflows:

- A dedicated learning mode with guided progression.
- User progress tracking and an analytics dashboard.
- Difficulty-based assessments with scoring.
- More personalized coaching and learning recommendations.
- Support for additional programming languages.

## Collaboration and author

This portfolio repository presents a standalone copy of work developed collaboratively as a final-year project. The original collaboration repository is [S2P-AI-Labs/java_ai_coach](https://github.com/S2P-AI-Labs/java_ai_coach).

- **Author:** Vinit Vishwajit Sarnaik
- **Education:** Final-year BE project, Computer Science & Engineering
- **Email:** [vinitsarnaik2502@gmail.com](mailto:vinitsarnaik2502@gmail.com)
- **GitHub:** [Vinitsarnaik/java_ai_coach](https://github.com/Vinitsarnaik/java_ai_coach)

## Before public deployment

This repository is intended for portfolio presentation and local development. Before deploying it as a public service, review authentication and authorization, configure CORS for the intended origins, protect uploaded files, and use managed secrets with appropriately restricted database and vector-store credentials.
