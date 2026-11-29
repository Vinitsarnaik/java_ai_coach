# JavaAI Coach 🚀

### AI-Powered Java Learning Assistant with Voice Interaction

JavaAI Coach is an AI-powered learning platform for beginners and intermediate learners. Ask Java questions, explore code examples, practice with AI-generated questions, prepare for interviews, or ask for a study plan. You can also add PDF study material to a chat space so answers can use relevant document context.

This is a standalone portfolio copy of a collaborative final-year project. The original collaboration repository is [S2P-AI-Labs/java_ai_coach](https://github.com/S2P-AI-Labs/java_ai_coach).

[🎥 Watch the project walkthrough](https://raw.githubusercontent.com/Vinitsarnaik/java_ai_coach/refs/heads/interview-copy/media/java-ai-coach-walkthrough.mp4) · [Portfolio repository](https://github.com/Vinitsarnaik/java_ai_coach)

## ✨ Features

- **Java AI tutor:** Get structured explanations, Java examples, key points, practice exercises, summaries, and follow-up suggestions.
- **MCQ practice:** Ask the assistant to create multiple-choice questions with answers and explanations.
- **Interview preparation:** Request Java mock-interview questions with expected answer points and code examples.
- **Learning plans:** Ask for a Java learning path or study plan.
- **Voice interaction:** Speak questions in browsers that support speech recognition, and listen to answers with browser text-to-speech.
- **Document-grounded chat:** Upload PDF study material to a chat space and retrieve relevant context for questions.
- **Streaming answers:** See AI responses arrive in the chat as they are generated.
- **Accounts and chat spaces:** Register, log in, organize topics, and return to saved conversations.
- **PDF export:** Download a conversation from the chat interface.

MCQs, interview preparation, and learning plans are generated in chat when requested. The project does not currently have separate quiz, interview-session, or learner-progress workflows.

## 🎬 Project walkthrough

The recording shows a sample prompt requesting a point-wise explanation of five Java principles with code. The assistant responds with definitions and Java examples of the SOLID principles. The chat screen also shows the conversation view and PDF download control.

GitHub may not preview the 41.5 MB video in its repository viewer. Use the [direct video link](https://raw.githubusercontent.com/Vinitsarnaik/java_ai_coach/refs/heads/interview-copy/media/java-ai-coach-walkthrough.mp4) to open or download it. This is a recording, not a hosted live demo; live AI responses require the backend services and an active Mistral API quota.

## 🏗️ How it works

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

1. The user asks a Java question by text or supported browser speech input.
2. The backend retrieves relevant content from that chat space's Pinecone namespace when reference material is available.
3. Mistral generates a response using the question, recent question context, and retrieved document context.
4. FastAPI streams the answer to the React client and saves the completed exchange in MongoDB.
5. The client can read the answer aloud using browser text-to-speech.

Uploaded reference documents are parsed and embedded with a Mistral embedding model before being stored in Pinecone.

## 🛠️ Technology

| Area | Technologies |
| --- | --- |
| Frontend | React, Vite, React Bootstrap, React Markdown, Sass |
| Backend | Python, FastAPI |
| Persistence | MongoDB |
| Document retrieval | Pinecone, LangChain |
| AI | Mistral embeddings and chat models |
| Voice | Browser Web Speech APIs |

## 🚀 Run locally

### Prerequisites

- Python 3.11
- Node.js and npm
- MongoDB (local or hosted)
- Pinecone account
- Mistral API key with available API quota or credits

### 1. Clone the portfolio repository

```bash
git clone https://github.com/Vinitsarnaik/java_ai_coach.git
cd java_ai_coach
```

### 2. Set up the backend

From the repository root, create a virtual environment and install dependencies:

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

Update `.env` with your own MongoDB, Mistral, Pinecone, and JWT settings:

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
| `JWT_SECRET` | Secret used to sign access tokens |
| `JWT_ALGO` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token expiry setting |

Use a unique, strong `JWT_SECRET`. Keep `.env` private and never commit API keys, passwords, or other secrets. The Pinecone index dimension must match the embedding model's output dimension.

Start the API from the repository root:

```powershell
uvicorn app:app --reload --port 9000
```

Open the FastAPI documentation at [http://127.0.0.1:9000/docs](http://127.0.0.1:9000/docs).

### 3. Set up the frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Vite prints the frontend URL when it starts (normally [http://localhost:5173](http://localhost:5173)).

## 📁 Project structure

```text
frontend/   React client and user interface
routers/    FastAPI route definitions
services/   Authentication, chat, document, and retrieval logic
models/     API models and MongoDB document schemas
config/     Database and application configuration
utils/      JWT, document processing, and shared helpers
media/      Project walkthrough video
```

## ✅ Validation

The frontend includes lint and production-build scripts:

```powershell
cd frontend
npm run lint
npm run build
```

There is currently no automated Python or frontend test suite in the repository.

## 🔮 Future ideas

These are possible future improvements, not currently implemented as dedicated application workflows:

- Guided learning mode and progress tracking.
- Difficulty-based assessments with scoring.
- More personalized recommendations and coaching.
- Analytics dashboard.
- Support for additional programming languages.

## 👨‍💻 Author

- **Name:** Vinit Vishwajit Sarnaik
- **Education:** Final-year BE project, Computer Science & Engineering
- **Email:** [vinitsarnaik2502@gmail.com](mailto:vinitsarnaik2502@gmail.com)
- **GitHub:** [Vinitsarnaik/java_ai_coach](https://github.com/Vinitsarnaik/java_ai_coach)

## 🔒 Deployment notes

This repository is intended for portfolio presentation and local development. Before deploying publicly, review authentication and authorization, configure CORS for the intended origins, protect uploaded files, and use managed secrets with appropriately restricted database and vector-store credentials.
