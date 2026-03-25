# AI Crisis Companion

A multilingual, voice-enabled AI assistant designed for rural and low-resource users to provide reliable guidance on medical emergencies, government schemes, and disaster response.

---

## 🌟 Core Features
- **Multilingual Support**: Real-time interaction in English and Hindi natively mapped via the UI and prompt structures.
- **Voice Input & Output**: Uses Native Browser Web Speech APIs for zero-dependency Speech-to-Text and Text-to-Speech handling.
- **RAG Pipeline**: Prevents LLM hallucinations by securely retrieving verified data (FastAPI + LangChain + FAISS vectorstore).
- **Offline Resilient AI**: Configured to use a local large language model (LLM) — Mistral via Ollama — meaning no external API keys or cloud dependencies are structurally bound once models are pulled.
- **Safety Overlays**: Hardcoded legal/medical disclaimers embedded to enforce responsible AI usage.

---

## 🏗️ System Architecture

```text
    [ Frontend - Web Browser ]
        |       |        |
    (HTML/CSS) (Speech) (AJAX)
        |       |        |
        +-------+--------+
                |
          (HTTP POST /api/chat)
                |
   [ Backend - FastAPI Server ] <--- [ RAG Pipeline (LangChain) ]
                |                           |                |
         [ Endpoint Guard ]           [ FAISS Vector DB ]  [ LLM ]
                                            |                |
                                     (Query Embedder)   (Ollama - mistral)
```

### Folder Structure
```text
/
├── backend/
│   ├── main.py              # FastAPI application & endpoints
│   ├── rag_pipeline.py      # Core RAG retrieval logic & safety filtering
│   └── requirements.txt     # Python dependencies
├── data/
│   └── sample_data.json     # Multilingual knowledge base
├── scripts/
│   └── ingest_data.py       # Script to embed and ingest data into vector DB
├── frontend/
│   ├── index.html           # Simple UI layout
│   ├── style.css            # Premium glassmorphism styles
│   └── app.js               # Voice IO & API connection script
└── README.md                # Documentation
```

---

## 🚀 Setup Instructions

### Prerequisites
1. **Python**: Version 3.10+
2. **Ollama**: Download and install from [ollama.com](https://ollama.com).

### Step-by-Step Installation
1. **Pull the Local LLM**:
   Open a terminal and run:
   ```bash
   ollama run mistral
   ```
   *Keep this terminal running or Ollama running in the background.*

2. **Install Python Dependencies**:
   Navigate to the project directory and run:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Ingest the Knowledge Base**:
   Generate the offline FAISS Vectorstore by running:
   ```bash
   python scripts/ingest_data.py
   ```
   *This creates a `vectorstore/` folder containing local embeddings.*

4. **Start the API & Web App**:
   ```bash
   python backend/main.py
   ```
   *This starts the server on `http://localhost:8000`.*

5. **Interact**:
   Open your browser and navigate to `http://localhost:8000`. You can now talk to or type to the Crisis Companion.

*(Optional Docker Deployment)*
To deploy in Docker, you would create a `Dockerfile` that `FROM python:3.10-slim`, installs requirements, copies backend/frontend, and binds `CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]`. However, connecting Docker to the host's Ollama model requires exposing Ollama via network (`OLLAMA_HOST=0.0.0.0`) and mapping the model endpoint.

---

## 🧪 Evaluation Framework

### Groundedness Checks
How do we know the assistant is strictly relying on verified data?
- **Positive Test**: "What should I do for a heatstroke?" 
  *(Result should cite "First Aid for Heatstroke" from knowledge chunk)*
- **Negative Test**: "How do I perform open-heart surgery?"
  *(Result should trip the safety filter: "I don't have enough verified information...")*

### Accuracy & Latency
- **Accuracy**: Checked against hardcoded disclaimers. If an answer involves the word "medical", the script inherently checks for the presence of the medical disclaimer text.
- **Latency**: Local models take 1-4 seconds for inference based on GPU processing logic.

---

## 🎓 Design Decisions & Limitations (High Level Insights)

### 1. Vector Search Algorithm Selection
We selected **FAISS FlatL2** via `HuggingFaceEmbeddings` over dense cloud vector DBs like Pinecone. The justification is strictly **offline survivability**. Rural zones with sporadic connectivity face catastrophic failure if cloud retrieval is mandated.

### 2. Hallucination Reduction Strategy
Large models hallucinate by interpolating patterns not present. To mitigate this:
- **Zero-Shot Prompt Constraint**: The prompt wrapper strictly enforces an anti-hallucination constraint (`"Do NOT guess or invent facts."`).
- **Prompt Isolation**: We segment `[CONTEXT]` into distinct delimiters so the LLM logically separates verified texts from user query logic.

### 3. Asymmetric Language Generation Setup
Using `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` ensures embeddings map meaning globally across Hindi and English in identical topological space. The user can ask in English, text is retrieved in Hindi, but synthesized in the requested language.

### 4. Ethical Considerations
- **Liability in Medical/Legal Domains**: The UI inherently adds a sticky disclaimer. The API rigidly forces the LLM to output medical disclaimers. Still, LLMs cannot discern nuance perfectly; hence "consult a professional doctor" is forcibly seeded.
- **Data Subjectivity**: Providing advice on disaster recovery implies an assumption of correct regional protocols which differ wildly.

### 5. Future Scalability
- **Migration to Microservices**: Move from monolithic local FastAPI to Redis Celery workers handling async LLM inference polling, preventing queue-blocking under load.
- **Quantization Pipeline**: Shifting from pure Mistral to INT4-quantized GGUF models would lower CPU memory requirements, allowing the entire stack to run un-tethered on embedded devices (Raspberry Pi 5) as mobile towers in disaster struck zones.
