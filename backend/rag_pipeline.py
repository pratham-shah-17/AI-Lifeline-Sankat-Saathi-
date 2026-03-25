import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.llms import Ollama

class CrisisAssistantRAG:
    def __init__(self, model_name="llama3"):
        """
        Initializes the Retrieval-Augmented Generation (RAG) system.
        Uses Ollama for the local offline LLM and HuggingFace for embeddings.
        """
        # Define paths relative to this script
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.vectorstore_path = os.path.join(base_dir, "vectorstore")
        
        self.vectorstore = None
        # We use a locally hosted open-source model via Ollama for offline capability
        self.llm = Ollama(model=model_name)
        
        # Multilingual embedding model for English + Hindi
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        self.init_vectorstore()

    def init_vectorstore(self):
        """Loads the FAISS vectorstore if it exists."""
        if os.path.exists(os.path.join(self.vectorstore_path, "index.faiss")):
            self.vectorstore = FAISS.load_local(
                self.vectorstore_path, 
                self.embeddings, 
                allow_dangerous_deserialization=True
            )
            print("Vector store loaded successfully.")
        else:
            print("WARNING: Vector store not found. Please run scripts/ingest_data.py to enable Document Retrieval.")

    def generate_response(self, query: str, language: str = "en") -> dict:
        """
        Retrieves context and generates a protected response using the LLM. 
        """
        context = ""
        sources = []

        if self.vectorstore:
            # 1. Retrieve the top 3 most relevant knowledge chunks
            docs = self.vectorstore.similarity_search(query, k=3)
            context = "\n\n".join([f"Doc: {d.page_content}" for d in docs])
            sources = list(set([d.metadata.get("title", "Unknown Source") for d in docs]))
        else:
            context = "No trusted database found. Offline degraded mode."

        # 2. Augment request with strict safety filters & hallucination checks
        prompt = f"""You are 'AI Crisis Companion', a helpful AI assistant for rural and low-resource communities.
You provide safe and reliable answers about Medical emergencies, Government schemes, and Disaster responses.
Target Language: {language} (You MUST respond fluently ONLY in this language).

CRITICAL SAFETY RULES:
1. Medical/Legal Advice: If the question relates to medical injury, illness, or legal matters, you MUST end your response with: 
   "Disclaimer: I am an AI. Please consult a professional doctor or local authorities (e.g., 108 in India)."
2. Anti-Hallucination: Use only the Context provided below. If the context does not fully answer the question, state: "I don't have enough verified information on this specific topic. Please contact local authorities." Do NOT guess or invent facts.
3. Keep the response very concise, empathetic, and simple to understand for someone with low literacy. Remove unnecessary jargon.

===== CONTEXT =====
{context}
===================

User Query: {query}

Response:"""

        # 3. Generate response using local model
        try:
            response = self.llm.invoke(prompt)
        except Exception as e:
            print(f"LLM Error: {e}")
            return {
                "response": "Ensure you have installed Ollama and pulled the llama3 model ('ollama run llama3'). The AI engine is currently unreachable.",
                "sources": []
            }

        return {
            "response": response.strip(),
            "sources": sources
        }
