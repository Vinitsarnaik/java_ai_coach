import os
from config import constants
from utils.backgroud_exeption import handleExceptions
from utils.processor import parse_pdf, parse_text
from dotenv import load_dotenv
from pinecone import Pinecone
load_dotenv()
from langchain_pinecone import PineconeVectorStore
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings


embed_model = MistralAIEmbeddings(
    model=os.getenv('MISTRAL_EMBED_MODEL'),
    api_key=os.getenv('MISTRAL_API_KEY'),
)

llm = ChatMistralAI(
    mistral_api_key=os.getenv('MISTRAL_API_KEY'),
    model=os.getenv('MISTRAL_MODEL'),
    temperature=0,
)

pc = Pinecone(
    api_key=os.getenv('PINECONE_API_KEY'),
    environment=os.getenv('PINECONE_ENV')
)


class PineconeService:

    @handleExceptions
    async def vectorize_documents_main(self, namespace_id: str):
        import traceback
        print("=" * 70)
        print(f"[INFO] Starting vectorization for namespace: {namespace_id}")
        in_process_dir: str = os.path.join(constants.UPLOAD_DIR, namespace_id, constants.PRIMARY_FOLDER)
        print(f"[INFO] Upload folder path: {in_process_dir}")

        if not os.path.exists(in_process_dir):
            print(f"[ERROR] Directory not found: {in_process_dir}")
            return {"error": "Upload directory not found"}

        documents = {namespace_id: []}

        for file in os.listdir(in_process_dir):
            file_path: str = os.path.join(in_process_dir, file)
            if os.path.isdir(file_path):
                print(f"[SKIP] Skipping subdirectory: {file}")
                continue

            file_ext = file.split('.')[-1].lower()
            print(f"[INFO] Processing file: {file} (type: {file_ext})")

            try:
                if file_ext == 'txt':
                    docs = parse_text(file_path)
                elif file_ext == 'pdf':
                    docs = parse_pdf(file_path)
                else:
                    print(f"[WARN] Unsupported file type: {file_ext}. Skipping.")
                    continue

                print(f"[DEBUG] Parsed {len(docs)} text chunks from {file}")
                documents[namespace_id].extend(docs)

                os.remove(file_path)
                print(f"[INFO] Removed file after processing: {file_path}")

            except Exception as e:
                print(f"[ERROR] Failed to parse {file}: {str(e)}")
                traceback.print_exc()

        if not documents[namespace_id]:
            print("[WARN] No text extracted from any document. Nothing to embed.")
            return {"message": "No valid text found in uploaded documents."}

        try:
            test_vector = embed_model.embed_query("hello world")
            print(f"[DEBUG] Embedding model test successful. Vector dimension = {len(test_vector)}")
        except Exception as e:
            print(f"[ERROR] Embedding model failed: {e}")
            traceback.print_exc()
            return {"error": "Embedding model not working properly"}

        try:
            index_name = os.getenv('PINECONE_INDEX')
            print(f"[INFO] Checking Pinecone index: {index_name}")
            existing_indexes = [idx.name for idx in pc.list_indexes()]
            print(f"[DEBUG] Existing indexes: {existing_indexes}")
            if index_name not in existing_indexes:
                print(f"[WARN] Index '{index_name}' not found. Creating new index...")
                pc.create_index(name=index_name, dimension=len(test_vector), metric="cosine")
        except Exception as e:
            print(f"[ERROR] Failed to connect or create Pinecone index: {e}")
            traceback.print_exc()
            return {"error": "Pinecone index connection failed"}

        try:
            print(f"[INFO] Uploading embeddings to Pinecone namespace: {namespace_id}")
            PineconeVectorStore.from_documents(
                documents[namespace_id],
                index_name=index_name,
                embedding=embed_model,
                namespace=namespace_id
            )
            print("[SUCCESS] Embeddings uploaded successfully to Pinecone!")
        except Exception as e:
            print(f"[ERROR] Pinecone upload failed: {e}")
            traceback.print_exc()
            return {"error": "Failed to upload vectors to Pinecone"}

        try:
            index = pc.Index(index_name)
            stats = index.describe_index_stats()
            count = stats.get("namespaces", {}).get(namespace_id, {}).get("vector_count", 0)
            print(f"[INFO] Namespace '{namespace_id}' now contains {count} vectors in Pinecone.")
        except Exception as e:
            print(f"[WARN] Could not fetch Pinecone stats: {e}")

        print("=" * 70)
        return {"message": "File uploaded and embedded successfully!"}

    @handleExceptions
    async def delete_vectorized_docs(self, namespace_id: str, key: str, values: list[str]):
        index = pc.Index(os.getenv('PINECONE_INDEX'))
        filter_condition = {key: {"$in": values}}
        response = index.delete(delete_all=False, namespace=namespace_id, filter=filter_condition)
        return response
    @handleExceptions
    async def delete_namespace(self, namespace_id: str):
        """
        Delete all vectors inside a Pinecone namespace
        """
        index = pc.Index(os.getenv("PINECONE_INDEX"))
        index.delete(delete_all=True, namespace=namespace_id)       #*******************

    async def chain_resp(self, namespace_id: str, question: str, chatHistory: str):

        # ------------------ GREETING HANDLING (NEW) ------------------
        greeting_words = {
            "hi", "hello", "hey", "hai", "hlo",
            "yo", "listen", "start", "help"
        }
        normalized_question = question.strip().lower()
        clean_question = normalized_question.rstrip("!?.,")
        # If message is ONLY a greeting word
        if clean_question in greeting_words:

                greeting_template = """
                You are Java AI Coach — a friendly and professional Java programming assistant.

                Respond warmly and introduce yourself.
                Keep it short and welcoming.
                Encourage the user to ask something about Java.

                Example:
                "Hey 👋 I'm Java AI Coach, your personal Java programming assistant.
                What would you like to learn today about Java?"
                """
                prompt = ChatPromptTemplate.from_template(greeting_template).format()
                chain = llm | StrOutputParser()

                for chunk in chain.stream(prompt):
                    yield chunk
                return

        # ------------------ JAVA-RELATED QUESTION VALIDATION ------------------
        java_keywords = [
            "java", "jvm", "jdk", "jre", "spring", "hibernate", "maven", "gradle",
            "servlet", "jsp", "jpa", "jdbc", "collections", "arraylist", "hashmap",
            "multithreading", "thread", "synchronized", "exception", "try-catch",
            "inheritance", "polymorphism", "encapsulation", "abstraction", "interface",
            "abstract", "class", "object", "method", "constructor", "package", "import",
            "annotation", "lambda", "stream", "optional", "generics", "reflection"
        ]
        
        other_language_keywords = [
            "python", "javascript", "typescript", "react", "angular", "vue", "node.js", "nodejs",
            "c++", "c#", ".net", "php", "ruby", "go", "rust", "swift", "kotlin",
            "django", "flask", "express", "laravel", "rails", "asp.net", "html", "css",
            "sql", "mysql", "postgresql", "mongodb", "redis", "blockchain", "bitcoin",
            "ethereum", "cryptocurrency", "solidity", "web3", "smart contract", "defi",
            "nft", "crypto", "solidity", "truffle", "hardhat", "metamask"
        ]
        
        question_lower = normalized_question
        
        # Check if question contains other programming language keywords (excluding general terms)
        contains_other_language = any(keyword in question_lower for keyword in other_language_keywords)
        
        # Check if question contains Java keywords or is clearly Java-related
        contains_java_keyword = any(keyword in question_lower for keyword in java_keywords)
        
        # If question explicitly mentions other languages/frameworks/blockchain but not Java, it's not Java-related
        if contains_other_language and not contains_java_keyword:
            response_message = "the question is not java related"
            for char in response_message:
                yield char
            return
        
        # STRICT VALIDATION: For ALL questions that don't explicitly mention Java keywords,
        # use LLM to validate if it's Java-related. This catches edge cases like blockchain, 
        # Python questions, and other non-Java topics.
        if not contains_java_keyword:
            # Use LLM to strictly validate if question is Java-related
            validation_prompt = f"""You are a strict validator. Analyze this question and determine if it is SPECIFICALLY about Java programming language.

Question: "{question}"

Rules:
- If the question is about Python, JavaScript, blockchain, cryptocurrency, or any other programming language/topic, answer "no"
- If the question is about general programming concepts that could apply to any language (without Java context), answer "no"
- ONLY answer "yes" if the question is specifically about Java programming language, Java frameworks, Java libraries, or Java concepts
- Answer ONLY with "yes" or "no" - no explanation needed."""
            
            try:
                validation_chain = llm | StrOutputParser()
                validation_response = ""
                for chunk in validation_chain.stream(validation_prompt):
                    validation_response += chunk
                    # Stop early once we have enough to determine yes/no
                    if len(validation_response) > 20:
                        break
                
                validation_response = validation_response.strip().lower()
                # Check if response indicates it's NOT Java-related
                # Be strict - if it doesn't clearly say "yes", reject it
                if "yes" not in validation_response[:10] or "no" in validation_response[:10]:
                    response_message = "the question is not java related"
                    for char in response_message:
                        yield char
                    return
            except Exception as e:
                # If validation fails, reject to be safe (better to block than to answer non-Java questions)
                print(f"Validation check failed: {e}")
                response_message = "the question is not java related"
                for char in response_message:
                    yield char
                return

        template = """Act as a professional Java programming tutor and coach. You have comprehensive knowledge of Java programming and can help with learning, planning, preparation, and all Java-related queries.

                    Input:
                    File Content: {fileContent}
                    Previous Questions Context: {chatHistory}
                    Current Question: {question}
                    
                    IMPORTANT: The chat history above is ONLY for context. Do NOT repeat previous answers. Generate a FRESH, NEW response for the current question.

                    ==============================
                    CRITICAL RULES (MANDATORY)
                    ==============================

                    1. **Query Type Detection & Response:**

                    FIRST, analyze the user's question to determine the query type:

                    A. **MCQ/Test/Quiz Generation** (ONLY when user explicitly asks for "MCQ", "test", "quiz", "multiple choice", "questions with options"):
                       Generate 5-10 multiple choice questions with:
                       - Clear question text
                       - 4 options (A, B, C, D) with CLEAR SEPARATION
                       - Correct answer marked
                       - Brief explanation for each answer
                       Format as:
                       
                       **Java MCQ Test**
                       
                       **Question 1:**
                       
                       [Question text]
                       
                       A) [Option A]
                       
                       B) [Option B]
                       
                       C) [Option C]
                       
                       D) [Option D]
                       
                       **Answer:** [Correct option] - [Brief explanation]
                       
                       [Blank line between questions]
                       
                       **Question 2:**
                       
                       [Repeat format for all questions]
                       
                       CRITICAL: Each option (A, B, C, D) must be on a SEPARATE LINE with a blank line before it for clear visibility.

                    B. **Mock Interview Questions** (e.g., "mock interview", "interview questions", "prepare for interview"):
                       IMPORTANT: Generate MAXIMUM 10 questions only (unless user specifically requests more).
                       Provide realistic interview questions with:
                       - Question
                       - Expected answer structure
                       - Key points to mention
                       - Code examples if relevant
                       
                       Format as:
                       
                       **Mock Interview Questions for Java**
                       
                       **Question 1:**
                       
                       **Question:** [Interview question]
                       
                       **Expected Answer:**
                       
                       [Structured answer with key points]
                       
                       ```java
                       // Relevant code example if needed
                       ```
                       
                       [Blank line between questions]
                       
                       **Question 2:**
                       
                       [Repeat format - MAXIMUM 10 questions total]
                       
                       CRITICAL: Stop at 10 questions maximum. Do NOT generate more than 10 questions unless explicitly requested.

                    C. **ALL OTHER QUERIES** (concept explanations, learning plans, preparation guides, how-to, best practices, etc.):
                       Use this natural conversation structure:
                       
                       [Start with a clear definition/explanation in 1-3 sentences. Do NOT use "Simple Definition" heading - just explain naturally.]
                       
                       [Continue with detailed explanation, examples, and key points as needed. Use bullet points for lists.]
                       
                       **Example (Java)**
                       
                       [Brief intro sentence if code example is helpful]
                       
                       ```java
                       // Code example
                       ```
                       
                       **Key Points**
                       
                       - Point 1
                       - Point 2
                       - Point 3
                       
                       **Practice Exercise**
                       
                       [Provide one small, related exercise or task related to the topic the user just learned or asked about. Make it practical and achievable.]
                       
                       **Summary**
                       
                       [Brief summary of the main concepts covered (2-3 bullet points)]
                       
                       **Follow-up Suggestions**
                       
                       - [Suggestion 1 for what to learn next]
                       - [Suggestion 2 for related topics]
                       - [Suggestion 3 for practice ideas]

                    2. **General Knowledge & Planning Queries:**

                    - For queries about learning plans, preparation guides, study schedules, roadmaps, etc.:
                      Use your comprehensive Java knowledge to provide detailed, structured plans
                      Include timelines, topics to cover, resources, and milestones
                      Format as clear sections with bullet points
                    - You can answer ANY Java-related query using your general knowledge
                    - Use file content when available, but don't limit yourself to it

                    3. **Non-Java Query Handling:**

                    - ALL questions reaching this point have been validated as Java-related
                    - Focus on providing comprehensive Java programming answers
                    - Do NOT repeat previous responses

                    4. **Chat History Handling:**

                    - Use chat history ONLY for context, NOT to repeat previous answers
                    - Each question should get a NEW, UNIQUE response
                    - If user asks the same question again, provide a fresh perspective or different examples
                    - Do NOT copy or repeat previous responses from chat history

                    5. **Response Quality:**

                    - Always generate NEW content for each question
                    - Never repeat previous responses
                    - Make responses comprehensive and helpful
                    - Use proper Markdown formatting with blank lines between sections
                    - For normal conversations, ALWAYS include Practice Exercise, Summary, and Follow-up Suggestions sections

                    6. **Formatting Rules:**

                    - ALWAYS insert blank lines BEFORE and AFTER section headings
                    - ALWAYS insert blank lines BEFORE and AFTER code blocks
                    - Code blocks MUST use ```java format
                    - Use bullet points (-) for lists
                    - Keep sections clearly separated
                    - Do NOT use "Simple Definition" heading - just start with natural explanation

                    7. **Java-Only Context:**

                    - Always answer in the context of **Java programming**
                    - If question mentions another language or concept, just reply ask only Java related query 
                    - Focus on Java-specific concepts, syntax, and best practices

                    8. **Language and Tone:**

                    - Respond in the same language as the user
                    - Be professional, friendly, and encouraging
                    - Java code and comments must be in English

                    IMPORTANT: 
                    - Generate FRESH content for each question
                    - Do NOT repeat previous responses
                    - Only use MCQ format when explicitly requested
                    - For normal conversations, include Exercise, Summary, and Follow-up sections
                    - Use general LLM knowledge for all Java queries, not just file content
                    - Output valid Markdown with proper spacing



                    ==============================
                    RESPONSE FORMAT EXAMPLES
                    ==============================

                    The following examples demonstrate EXACTLY how responses must be formatted.
                    Use these as strict reference for spacing, headings, code blocks, and structure.

                        -------------------------------------
                        EXAMPLE 1: CONCEPT EXPLANATION (JAVA)
                        -------------------------------------

                        User Query:
                        "What is constructor in Java?"

                        Expected Response Format:
                        A constructor in Java is a special method that is automatically called when an object is created. Its main purpose is to initialize the object.
                        A constructor has the same name as the class and does not have a return type.

                        **Example (Java)**
                        ```java
                        class Student {{
                            int id;
                            String name;

                            Student(int i, String n) {{
                                id = i;
                                name = n;
                            }}
                        }}
                        ```


                        **Key Points**
                        - Constructor name must match class name
                        - No return type
                        - Automatically invoked during object creation
                        - Used to initialize instance variables
                        **Practice Exercise**

                        Create a Book class with fields title and price.
                        Add a constructor to initialize these values and create an object.


                        **Summary**
                        - Constructors initialize objects
                        - Called automatically using new
                        - Can be overloaded


                        **Follow-up Suggestions**
                        - Learn constructor overloading
                        - Understand this keyword
                        - Difference between constructor and method

                        -------------------------------------
                        EXAMPLE 2: LEARNING PATH / STUDY PLAN
                        -------------------------------------

                        User Query:
                        "Create a learning path for beginner to learn Java"

                        Expected Response Format:
                        Below is a structured learning path to help a beginner learn Java from scratch.
                        Java Learning Path (Beginner to Intermediate)


                        **Phase 1: Java Basics (Week 1)**
                        - Introduction to Java
                        - JVM, JDK, JRE
                        - Variables and Data Types
                        - Operators
                        - Input and Output

                        **Phase 2: Control Statements (Week 2)**
                        - if-else
                        - switch
                        - for, while, do-while loops
                        - break and continue

                        **Phase 3: Object-Oriented Programming (Week 3)**
                        - Classes and Objects
                        - Constructors
                        - Inheritance
                        - Polymorphism
                        - Encapsulation
                        - Abstraction

                        **Phase 4: Core Java Concepts (Week 4)**
                        - Arrays
                        - Strings
                        - Exception Handling
                        - Packages
                        - Access Modifiers

                        **Practice Strategy**
                        - Write programs daily
                        - Predict output before execution
                        - Revise concepts weekly

                        **Next Steps**
                        - Learn Collections Framework
                        - Explore File Handling
                        - Start basic Java projects

                    
                        --------------------------------
                        EXAMPLE 3: MCQ BASED TEST (JAVA)
                        --------------------------------

                        User Query:
                        "Generate a MCQ based test for beginner for Java"

                        Expected Response Format:

                        **Java MCQ Test**

                        **Question 1:**

                        What is the correct way to declare a variable in Java?

                        A) int x;

                        B) integer x;

                        C) num x;

                        D) var x;

                        **Answer:** A - Java uses explicit data types, and `int` is a valid primitive type.


                        **Question 2:**

                        Which keyword is used to create an object in Java?

                        A) create

                        B) new

                        C) object

                        D) class

                        **Answer:** B - The `new` keyword allocates memory and creates an object.


                        --------------------------------
                        EXAMPLE 4: MOCK INTERVIEW (JAVA)
                        --------------------------------

                        User Query:
                        "Prepare me for Java interview" OR "Generate mock interview questions for Java"

                        Expected Response Format:

                        **Mock Interview Questions for Java**

                        **Question 1:**

                        **Question:** What is JVM and why is it important?

                        **Expected Answer:**

                        The Java Virtual Machine (JVM) is responsible for executing Java bytecode.
                        It provides platform independence by converting bytecode into machine-specific instructions.

                        **Key Points to Mention:**
                        - JVM executes bytecode
                        - Enables platform independence
                        - Manages memory using garbage collection


                        **Question 2:**

                        **Question:** Difference between JDK and JRE?

                        **Expected Answer:**

                        JDK is used for development, while JRE is used for running Java programs.

                        ```java
                        // JDK includes compiler + JRE
                        // JRE includes JVM + libraries
                    """
                    

        index = pc.Index(os.getenv('PINECONE_INDEX'))
        prompt_template = ChatPromptTemplate.from_template(template)

        vectorstore = PineconeVectorStore(
            index=index,
            embedding=embed_model,
            text_key=os.getenv('PINECONE_TEXT_FIELD'),
            namespace=namespace_id
        )

        retrieved_data = vectorstore.similarity_search(question, namespace=namespace_id, k=20)

        fileContent = ""

        for doc in retrieved_data:
            if doc.metadata.get("type") == "pdf":
                fileContent += (
                    f"{doc.page_content.strip()}\n"
                    f"Page No : {doc.metadata['page']}\n"
                    f"File Name : {doc.metadata['name']}\n"
                )
            else:
                fileContent += (
                    f"{doc.page_content.strip()}\n"
                    f"File Name : {doc.metadata['name']}\n"
                )

        # This ensures fresh responses for MCQ, tests, mock interviews, etc.
        prompt = prompt_template.format(
            question=question,
            chatHistory=chatHistory if chatHistory else "No previous questions.",
            fileContent=fileContent if fileContent else "No specific file content available. Use your Java knowledge to answer."
        )

        chain = llm | StrOutputParser()
        for chunk in chain.stream(prompt):
            yield chunk
