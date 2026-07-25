# project/waapi_project/utils/aiAgent.py
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.docstore.document import Document
import json, os, shutil
from langchain_google_genai import GoogleGenerativeAI
from pydantic import SecretStr
from django.conf import settings
from customer_support.models import KnowledgeEntry

# Optional: Reset Chroma DB
if os.path.exists("chroma_store"):
    shutil.rmtree("chroma_store")

# === Load and structure knowledge base ===

def load_knowledge_json() -> list[Document]:
    kb_path = os.path.join(settings.BASE_DIR, "docs", "knowledge_base.json")

    # Ensure directory exists
    os.makedirs(os.path.dirname(kb_path), exist_ok=True)

    with open(kb_path, "r", encoding="utf-8") as f:
        kb = json.load(f)

    return [
        Document(
            page_content=item["content"],
            metadata={"category": item["category"], "subcategory": item["subcategory"]}
        )
        for item in kb
    ]


# def load_knowledge_entries() -> list[Document]:
#     entries = KnowledgeEntry.objects.filter()
#     docs = []
#     if entries:
#         for entry in entries:
#             lc_data = entry.to_langchain_doc()
#             docs.append(Document(
#                 page_content=lc_data["page_content"],
#                 metadata=lc_data["metadata"]
#             ))
#
#     return docs

# Load structured documents
docs = load_knowledge_json()
# docs = load_knowledge_entries()

# === Embed and store in vector DB ===
embedding = OllamaEmbeddings(model="nomic-embed-text")
vectordb = Chroma.from_documents(docs, embedding, persist_directory="chroma_store")
vectordb.persist()

# === Language model setup ===
llm = GoogleGenerativeAI(
    model="models/gemini-2.5-flash",
    google_api_key=SecretStr(settings.GOOGLE_GENAI_KEY)
)

# === Custom Prompt Template ===
custom_prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""
You are a professional AI support assistant for Ghana Communication Technology University (GCTU).

Use the context below to answer the user’s question.
Be concise and direct in your response.
Be welcoming and polite to welcoming greetings or intros.
If the context doesn't contain an answer, say:
"I'm sorry, I don't have that information at the moment. You may type 'help from human' or 'customer support' to reach a human agent."

--- CONTEXT ---
{context}
----------------

User Question: {question}

Answer:
"""
)

# === Build RetrievalQA Chain ===
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectordb.as_retriever(search_kwargs={"k": 3}),
    chain_type_kwargs={"prompt": custom_prompt},
    return_source_documents=False
)

# === Entry Point ===
def ask_agent(question: str) -> str:
    return qa_chain.run(question)

