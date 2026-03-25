import json
import os
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

def ingest():
    """Reads sample data, chunkifies it, embeds it, and stores it in FAISS."""
    base_dir = os.path.dirname(os.path.dirname(__file__))
    data_path = os.path.join(base_dir, 'data', 'sample_data.json')
    vectorstore_path = os.path.join(base_dir, 'vectorstore')
    
    # Ensure vectorstore dir exists
    os.makedirs(vectorstore_path, exist_ok=True)
    
    print(f"Loading data from {data_path}...")
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    docs = []
    for item in data:
        doc = Document(
            page_content=item['content'],
            metadata={"title": item['title'], "category": item['category']}
        )
        docs.append(doc)
        
    # Split text for better retrieval mapping
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
    split_docs = text_splitter.split_documents(docs)
    print(f"Created {len(split_docs)} chunks from the original documents.")
    
    print("Loading embedding model (this may take a minute on first run)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    
    print("Generating embeddings and building FAISS index...")
    vectorstore = FAISS.from_documents(split_docs, embeddings)
    
    vectorstore.save_local(vectorstore_path)
    print(f"SUCCESS: Vectorstore saved to {vectorstore_path}.")

if __name__ == "__main__":
    ingest()
