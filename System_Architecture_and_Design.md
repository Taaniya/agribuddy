
# System Architecture

Tech stack by functional layers to show exactly how data and inference flow through the system:
* **Document Parsing & Ingestion:** Docling — Used for high-fidelity document parsing, layout analysis, and chunk-ready text extraction.
* **Orchestration & Data Framework:** LlamaIndex — Manages the RAG pipeline data workflow, including data ingestion, node parsing, index management, and query routing.
* **Vector Embeddings:** Qwen-3 (Embedding Model) — Generates high-density semantic vector representations of text chunks for indexing and retrieval.
* **Local Inference & Model Serving:** Ollama — Serves as the orchestration layer for running, managing, and containerizing local LLMs and embedding models.
* **Large Language Model (LLM):** Qwen-3 (4-bit Quantized) — A resource-optimized, quantized local LLM utilized for synthesis, reasoning, and generating the final response.

## Core architectural advantages: -

* **Local-First & Privacy-Centric:** All embedding generation and LLM inference happen locally via Ollama, ensuring no proprietary data leaves the infrastructure boundary. 
* **Resource-Optimized Inference:** Utilizing a 4-bit quantized Qwen-3 model significantly reduces VRAM footprint and hardware requirements while maintaining high response accuracy. 
* **Advanced Layout Parsing:** Docling provides structural layout awareness (tables, headers, hierarchy) during extraction, preventing loss of context during chunking.

## Ingestion

### Parsing with `Docling`
Provides an elegant, out-of-the-box pipeline that handles scanned elements, recovers the text buried inside diagrams, and seamlessly structures everything into Markdown chunks for your vector database.

## LLM Choice

LLM - 8B Qwen 3 model optimized for 4-bit local execution



---

![High Level Architecture Flow](docs/AgriBuddy_Architecture_Ingestion.png)

---
**Future scope**
- Include documents in Hindi text (Include language detection, separate doc parser , and language translation to convert to English)



## Online Architecture Flow

---

![High Level Architecture Flow](docs/AgriBuddy_Architecture_HLD.png)


### RAG System

![High Level Architecture Flow](docs/AgriBuddy_Architecture_RAG_system.png)

---
# Future scope
- Use message queue to publish events for retrieving response from RAG system





# Some approaches

## Document parsing and ingestion -

To parse documents containing Hindi (such as PDFs, scanned pages, or structured text) and translate them into English using open-source models, you need a two-stage pipeline: Document Parsing / OCR (to extract text and layout) followed by Machine Translation (to convert Hindi to English).


* **PaddleOCR:** A lightweight, high-accuracy OCR engine with strong support for multilingual and Devanagari script recognition. 

* **AI4Bharat IndicTrans2 (AI4Bharat-IndicTrans2-Large-1B-Hindi-to-English):**
  * Type: Transformer-based multilingual NMT model (1 billion parameters). 
  * Strengths: Specifically built for all 22 scheduled Indian languages, offering high fluency, proper handling of Devanagari script, and strong contextual accuracy. 
  * License: MIT. 
  * Where to get it: Available on Hugging Face and via the AI4Bharat GitHub repository

**Thought** 

* Also experiment with multilingual embedding model, and see if that helps instead of parsing in Hindi and then translating it to English. 
* Will add more complexity when we start supporting user queries also in Hindi directly.



# Scope 
## V1 - Baseline
* Only English language supported in Documents 
* Only extract text 
* Try keeping streaming output, if possible, otherwise keep for future purpose. 
* Serving layer - vLLM 
* Make this conversational - Use LangGraph to make it conversational, persist chat history based on userid. Explore other frameworks & approaches to persist chat history in simplistic manner.


## Future scope - V2
* Support Hindi Devanagari language in Documents 
* Parse images in documents 
* Use Matriyoshka embeddings for efficiency - minimize memory usage and faster retrieval 
* Use multimodal embeddings model



## References -

* Set up vLLM in MacBook - https://docs.vllm.ai/projects/vllm-metal/en/latest/installation/#building-documentation
* Use this to serve Qwen3 models for embeddings, LLM and reranking
* Serve Qwen3 with vLLM in local - https://huggingface.co/Qwen/Qwen3-235B-A22B
* Use this to present system architecture - https://github.com/infiniflow/ragflow#-system-architecture


# Development Tracker

Done - 
* System architecture and designing, deciding tech stack
* Decide Database - PostGres to persist output
* Set up PostGres in local, created DB, tables with schema in codebase
* Setup up with alembic
* Create requirements.txt 
* Create LLM client
* Set up LLM inference and serving layer
* Installed docling
* Updated documentation with key design decisions for choosing Docling parser, Qwen3 LLM and Ollama inference server for running this app in local.
* Create project FE and BE directory - Done (high level)



* Next steps -
* Install and setup Docker in local
* Choose Vector DB and set up in local
* Set up ingestion layer - parser, chunking and indexing chunks in local vector DB - 1 - 1.5d
 
* Set up Interface json - input for BE, conversational bot, retriever. 
* Set up pydantic models. 
* Set up UI with 2 buttons - set up (to ingest documents & set up vector and BM25 index), reset to delete the indices from weaviate DB 
* Set up tracing at the end.
* Set up and install all dependencies. 
* Launch the app - invoke ingestion. (Maintain documents already stored in project directory)



## Artifacts to maintain for documentation -
* Sequence diagram (refer https://ranjankumar.in/why-asynchronous-processing-queues-are-the-backbone-of-agentic-ai )
* HLD diagram
* System design
* Written document to defend architectural choices made or describing requirements and the development approach
* Quantifiable outcome - latency, cost, throughput, RAG quality - retrieval and generation eval metrics








