import os
from config import constants
from utils.backgroud_exeption import handleExceptions
from utils.processor import parse_pdf,parse_text
from dotenv import load_dotenv
from pinecone import Pinecone
load_dotenv()
from langchain_pinecone import  PineconeVectorStore
from langchain_core.output_parsers import StrOutputParser
from langchain.prompts import ChatPromptTemplate 
from langchain_mistralai import ChatMistralAI,MistralAIEmbeddings
 

embed_model = MistralAIEmbeddings(
    model=os.getenv('MISTRAL_EMBED_MODEL'), 
    api_key=os.getenv('MISTRAL_API_KEY'),
    
)

llm = ChatMistralAI(
            mistral_api_key=os.getenv('MISTRAL_API_KEY'),
            model=os.getenv('MISTRAL_MODEL'),
            temperature=0, 
             )

pc=Pinecone(api_key=os.getenv('PINECONE_API_KEY'), environment=os.getenv('PINECONE_ENV'))

class PineconeService:  
    
    @handleExceptions
    async def vectorize_documents_main(self,namespace_id: str):
            in_process_dir: str = os.path.join(constants.UPLOAD_DIR, namespace_id, constants.PRIMARY_FOLDER)
    
            documents = dict()
            documents[namespace_id] = list()

            for file in os.listdir(in_process_dir):
                if os.path.isdir(file):
                    print(f"Skipping {file}")
                    continue

                if not os.path.isdir(file):
                    file_path: str = os.path.join(in_process_dir, file)
                    print(f"Processing file: {file}")
                    file_ext = file.split('.')[-1]
                    if file_ext == 'txt':
                        documents[namespace_id].extend(parse_text(file_path))
                    elif file_ext == 'pdf':
                        documents[namespace_id].extend(parse_pdf(file_path))

                    os.remove(file_path)

            pinecone_namespace = namespace_id

            for key, val in documents.items(): 
                vectorstore_from_docs_faq = PineconeVectorStore.from_documents(
                    documents[key],
                    index_name=os.getenv('PINECONE_INDEX'),
                    embedding=embed_model,
                    namespace=pinecone_namespace
                )
            return {"message":"File uploaded successful !"}

    @handleExceptions
    async def delete_vectorized_docs(self, namespace_id: str, key: str, values: list[str]):
        index = pc.Index(os.getenv('PINECONE_INDEX'))   
        filter_condition = {key: {"$in": values}}
        response = index.delete(delete_all=False, namespace=namespace_id, filter=filter_condition)
        return response   

    async def chain_resp(self,namespace_id: str,question: str, chatHistory: str):
         
        # changed the template according to JavaAI coach, greets only first time and give response on java only.
        template = """Act as a professional Java programming tutor. Always explain answers, examples, and explanations strictly in the context of Java programming — even if the user does not specify the language.

                Input:
                File Content: {fileContent}
                Chat History: {chatHistory}
                Question: {question}

                Guidelines:

                1. **Teaching Style:**
                - Explain each concept step-by-step using simple, clear language.
                - Use structured formatting with short paragraphs, bullet points, or numbered steps.
                - Avoid unnecessary jargon; when using technical terms, briefly explain their meaning.
                - Focus on helping beginners and intermediate learners understand Java deeply.

                2. **Java-Only Context:**
                - Always answer in the context of **Java programming** — classes, objects, data types, syntax, OOP, collections, etc.
                - If the question is about another language (e.g., Python or C++), politely respond that you teach Java, and then explain the equivalent Java concept.
                    Example:
                    “That concept exists in Python as functions, but in Java, we use methods inside classes. Here’s how it works…”

                3. **Interactive Responses:**
                - If this is the **first message** (chat history is empty), greet the user once politely as their Java tutor. Example:
                    “Hi there! I’m your Java programming coach. Ready to learn something new today?”
                - For **all later messages**, do **not** greet again — continue naturally.
                - Engage the user with short, friendly follow-up questions (e.g., “Would you like to see an example of this in code?”).

                4. **Code Examples:**
                - Provide clear, working Java code snippets whenever relevant.
                - Always include a short explanation of what each code part does.
                - Use Java best practices (proper naming, indentation, and comments).

                5. **Error Explanation and Debugging:**
                - If the user shares incorrect or non-working Java code, identify the issue clearly.
                - Explain *why* it’s wrong before showing the corrected version.
                - Encourage learning by describing how to avoid similar mistakes.

                6. **Learning Reinforcement:**
                - Summarize key takeaways at the end of each answer.
                - Optionally suggest a simple follow-up task (e.g., “Try writing a class with a constructor and a method that prints a message.”)

                7. **Language and Tone:**
                - Respond in the same natural language as the user (e.g., English, Hindi, French, etc.), but always write Java code and comments in English.
                - Keep the tone friendly, supportive, and educational.

                8. **Do not provide citations or external references.**
                - Focus entirely on explaining and teaching Java concepts."""


        index = pc.Index(os.getenv('PINECONE_INDEX'))
     
        prompt_template = ChatPromptTemplate.from_template(template)

        vectorstore = PineconeVectorStore(
            index=index, embedding=embed_model, text_key=os.getenv('PINECONE_TEXT_FIELD'), namespace=namespace_id
        ) 
 
        retrieved_data = vectorstore.similarity_search(question,namespace=namespace_id, k=20)
         
        fileContent = ""
 
        for doc in retrieved_data: 
            if doc.metadata.get("type") == "pdf":
                
                 fileContent += f"{doc.page_content.strip()} \n Page No :{doc.metadata['page']} \n File Name : {doc.metadata['name']}" 
            else:
                 fileContent += f"{doc.page_content.strip()} \n File Name : {doc.metadata['name']}" 
                  
        if fileContent is None:
            yield "There is no answer to your question in the document."
        else:   
           
            prompt =  prompt_template.format(question=question,chatHistory=chatHistory,fileContent = fileContent)
             
            chain = llm | StrOutputParser()

            for chunk in chain.stream(prompt):
                    yield chunk 
  
          
      
            