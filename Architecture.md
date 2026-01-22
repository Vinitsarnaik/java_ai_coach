graph TB

%% === STYLES ===
classDef core fill:#1E90FF,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;
classDef db fill:#9ACD32,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;
classDef external fill:#FFD700,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;

%% === USERS ===
User(("User<br/>Web Interface"))

%% === SHARED UTILITIES ===
LocalStorage["Browser Local Storage"]:::core
Environment["Environment Variables"]:::core

%% === BACKEND API SERVER ===
subgraph "Backend API Server"
    BackendApp["FastAPI App<br/>Main Application"]:::core

    UserRouter["/user Router<br/>User Management"]:::core
    ChatBotRouter["/chat-bot Router<br/>Chatbot Management"]:::core
    FilesRouter["/files Router<br/>File Management"]:::core

    UserService["User Service<br/>Handles User Operations"]:::core
    ChatBotService["Chat Bot Service<br/>Handles Chatbot Operations"]:::core
    ChatBotFilesService["Chat Bot Files Service<br/>Handles File Operations"]:::core
    PineconeService["Pinecone Service<br/>Vector DB Operations"]:::core
end

%% === FRONTEND ===
subgraph "Frontend (React SPA)"
    AppComponent["App.jsx<br/>Main Entry Point"]:::core
    MainRoute["MainRoute.jsx<br/>Route Definitions"]:::core
    ProtectedRoute["ProtectedRoute.jsx<br/>Auth Guard"]:::core

    LoginPage["Login Page"]:::core
    RegisterPage["Register Page"]:::core
    BotListPage["Bot List Page"]:::core
    ChatPage["Chat Page"]:::core

    ApiService["Api.service.js<br/>API Calls"]:::core
end

%% === EXTERNAL SERVICES ===
subgraph "External Services"
    MongoDB["MongoDB<br/>Persistent Storage"]:::db
    Pinecone["Pinecone<br/>Vector Similarity Search"]:::external
    LanguageModels["Language Models<br/>MistralAI / OpenAI"]:::external
end

%% === USER INTERACTIONS ===
User -->|"register / login"| UserRouter
User -->|"create chatbot"| ChatBotRouter
User -->|"upload files"| FilesRouter
User -->|"interact"| AppComponent

%% === FRONTEND FLOW ===
AppComponent -->|"defines routes"| MainRoute
MainRoute -->|"protected routes"| ProtectedRoute
ProtectedRoute -->|"checks token"| LocalStorage
AppComponent -->|"API calls"| ApiService

%% === BACKEND FLOW ===
UserRouter -->|"user ops"| UserService
ChatBotRouter -->|"chatbot ops"| ChatBotService
FilesRouter -->|"file ops"| ChatBotFilesService

%% === DATABASE OPERATIONS ===
UserService -->|"store users"| MongoDB
ChatBotService -->|"store bots"| MongoDB
ChatBotFilesService -->|"store file metadata"| MongoDB

%% === VECTOR & AI FLOW ===
ChatBotFilesService -->|"vectorize files"| Pinecone
ChatBotService -->|"vector search"| Pinecone
ChatBotService -->|"generate response"| LanguageModels

%% === CLEANUP ===
ChatBotService -->|"delete chatbot vectors"| Pinecone
ChatBotFilesService -->|"delete file records"| MongoDB

%% === RUNTIME ===
BackendApp -->|"init DB"| MongoDB
BackendApp -->|"load env"| Environment
ChatPage -->|"chat interaction"| ChatBotService
ChatBotService -->|"store chats"| MongoDB

