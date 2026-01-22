graph TB
%% === STYLES ===
classDef core fill:#1E90FF,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;
classDef db fill:#9ACD32,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;
classDef external fill:#FFD700,stroke:#000,color:#000,stroke-width:2px,rx:10px,ry:10px;

%% === USERS ===
User(("User<br/>Web Interface"))

%% === BACKEND API SERVER ===
subgraph "Backend API Server"
  App["FastAPI App<br/>Main Application"]:::core
  UserRouter["/user Router<br/>User Management"]:::core
  ChatBotRouter["/chat-bot Router<br/>Chatbot Management"]:::core
  FilesRouter["/files Router<br/>File Management"]:::core
  UserService["User Service<br/>Handles User Operations"]:::core
  ChatBotService["Chat Bot Service<br/>Handles Chatbot Operations"]:::core
  ChatBotFilesService["Chat Bot Files Service<br/>Handles File Operations"]:::core
  PineconeService["Pinecone Service<br/>Vector Database Operations"]:::core
end

User -->|"register/login"| UserRouter
UserRouter -->|"user operations"| UserService
User -->|"create chatbot"| ChatBotRouter
ChatBotRouter -->|"chatbot operations"| ChatBotService
User -->|"upload files"| FilesRouter
FilesRouter -->|"file operations"| ChatBotFilesService
ChatBotService -->|"vector operations"| PineconeService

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

User -->|"interact with"| AppComponent
AppComponent -->|"defines routes"| MainRoute
MainRoute -->|"protected routes"| ProtectedRoute
ProtectedRoute -->|"checks token"| localStorage
AppComponent -->|"API calls"| ApiService

%% === EXTERNAL SERVICES ===
subgraph "External Services"
  MongoDB["MongoDB<br/>Persistent Storage"]:::db
  Pinecone["Pinecone<br/>Vector Similarity Search"]:::external
  LanguageModels["Language Models<br/>MistralAI, OpenAI"]:::external
end

UserService -->|"stores user data"| MongoDB
ChatBotService -->|"stores chatbot data"| MongoDB
ChatBotFilesService -->|"stores file metadata"| MongoDB
ChatBotService -->|"vector operations"| Pinecone
ChatBotService -->|"generate responses"| LanguageModels

%% === DATA FLOW ===
User -->|"JWT token"| UserRouter
UserRouter -->|"validates token"| UserService
ChatBotRouter -->|"CRUD operations"| ChatBotService
FilesRouter -->|"upload files"| ChatBotFilesService
ChatBotFilesService -->|"vectorize files"| Pinecone

%% === DELETION AND CLEANUP ===
ChatBotService -->|"delete chatbot"| Pinecone
ChatBotFilesService -->|"delete files"| MongoDB

%% === RUNTIME DYNAMICS ===
App -->|"initializes DB connection"| MongoDB
App -->|"loads environment variables"| Environment
User -->|"interacts with chatbots"| ChatPage
ChatBotService -->|"streams responses"| LanguageModels
ChatBotService -->|"stores conversation logs"| MongoDB

%% === END OF DIAGRAM ===
