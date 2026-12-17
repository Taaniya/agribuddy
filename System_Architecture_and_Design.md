
# System Architecture

Tech stack by functional layers to show exactly how data and inference flow through the system:
* **Document Parsing & Ingestion:** Docling — Used for high-fidelity document parsing, layout analysis, and chunk-ready text extraction.
* **Orchestration & Data Framework:** LlamaIndex — Manages the RAG pipeline data workflow, including data ingestion, node parsing, index management, and query routing.
* **Vector Embeddings:** 
  * [Qwen-3-Embedding-0.6B Model](https://ollama.com/library/qwen3-embedding) (`qwen3-embedding:0.6b`) — Generates high-density semantic vector representations of text chunks for indexing and retrieval. This model version is best for high-throughput, low-latency, or edge/CPU deployments. 
  * Outputs up to 1,024 dimensions by default.
* **Local Inference & Model Serving:** Ollama — Serves as the orchestration layer for running, managing, and containerizing local LLMs and embedding models.
* **Large Language Model (LLM):** [Qwen3-8B](https://ollama.com/library/qwen3:8b) (4-bit Quantized) — A resource-optimized, quantized local LLM utilized for synthesis, reasoning, and generating the final response.
* **Database for hybrid search:** Weaviate - Open-source database capable of running hybrid search in production.  combines BM25 keyword search with HNSW vector indexing using relative score fusion by default.

## Core architectural advantages: -

* **Local-First & Privacy-Centric:** All embedding generation and LLM inference happen locally via Ollama, ensuring no proprietary data leaves the infrastructure boundary. 
* **Resource-Optimized Inference:** Utilizing a 4-bit quantized Qwen-3 model significantly reduces VRAM footprint and hardware requirements while maintaining high response accuracy. 
* **Advanced Layout Parsing:** Docling provides structural layout awareness (tables, headers, hierarchy) during extraction, preventing loss of context during chunking.

## Ingestion

### Parsing with `Docling`
Provides an elegant, out-of-the-box pipeline that handles scanned elements, recovers the text buried inside diagrams, and seamlessly structures everything into Markdown chunks for your vector database.

The Ingestion pipeline saves the ingestion cache to disk at `cache_path` (which is pipeline_cache.json in the cache directory).

Purpose: The cache tracks which documents have been processed by the ingestion pipeline. By persisting it to disk after a successful run, the pipeline can perform incremental upserts on subsequent runs - only processing new or changed documents instead of re-processing everything.

## LLM Choice

LLM - 8B Qwen 3 model optimized for 4-bit local execution


## Database for hybrid search

Weaviate, an open-source database, stands out for native multi-tenancy (one shard per tenant) and modular integrations that handle vectorization and reranking inside the database.
It supports multiple installation and deployment options for managed and self-hosted services including embedded weaviate for experimentation & prototyping on local, through Docker for small scale development and testing or on Kubernetes for scalable production deployment. 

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



## Best Practices for Retrieval Quality

* **Use Query Instruction Prefixes:** Qwen3-Embedding models perform noticeably better when search queries include a task instruction prefix (`Instruct: {task_description}\nQuery: {query}`), while stored document chunks are embedded as plain text without a prefix.
* **Adjust Dimensions (Matryoshka):** If your vector database slows down with 2,560- or 4,096-dimensional vectors, you can slice/truncate the output array to `1024` or `512` dimensions (and re-normalize) with minimal accuracy loss.
  * Because Qwen3-Embedding models are trained with Matryoshka Representation Learning (MRL), the most important semantic information is packed into the earliest elements of the vector. To adjust the dimension size, you slice the first N numbers from the embedding array and L2-normalize the resulting shorter vector.
  * Recent versions of Ollama natively support a dimensions parameter directly inside the `/api/embed endpoint`, handling slicing and normalization automatically on the server.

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
* Install and setup Docker in local
* Choose Vector DB and set up in local
* Set up ingestion layer - parser, chunking and indexing chunks in local vector DB. Done persisting embeddings for 1 document in local.
* Set up an API to trigger ingestion
* Set up and install all dependencies.
* Set up API endpoint to delete collection created during ingestion
* * Set up ingestion layer - parser, chunking and indexing chunks in local vector DB - 1 - 1.5d (To do for pending docs)
* Implement retrieval pipeline - with hybrid search
* Incorporate LLM based response generation module
* Incorporate capability to receive user input and invoke retriever. 
* Expose API to receive user input
* Set up Interface json - input for BE, conversational bot, retriever. 
* Set up pydantic models. 
* Launch the app with basic workflow - UI takes user query, FE invokes backend API, rewrites, performs retrieval and generates response
* Added capability to persist previous chats in sessions and retrieve - 24th Nov
* Switch to hybrid retrieval as default type
* Re-architected the system to be event-driven for ingestion - Incorporated Redis for message broker and celery for task queue, watchdog to detect changes in documents and trigger ingestion for every change.
* Package the entire app code using Docker. Add all the services / databases required to run our app into `compose.yaml` file so that anyone setting up this project can spin up the entire stack at once by running `docker compose up --build`
* Refine and check chunking. Current chunks are very small and isolated with no context of topic header or page header
* Set up tracing to observe chunks retrieved & evaluate LLM generation output accordingly
* Fixed minor bugs in preventing ingestion of duplicate docs across different ways- start, API, testing, celery etc.
* Enhancements in handling connections with LLM and Embedding model inference service and closing them when necessary. 
* Enhancement in chat session management to show previous chats for same session on UI on launching the app.
* Enhancements in chunking strategy to improve retrieval relevance and import response generation quality.

Next steps -
* Enable Google SSO / Oauth / Access control
* Set up UI with 2 buttons - set up (to ingest documents & set up vector and BM25 index), reset to delete the indices from weaviate DB  
* Set up API for retrieval (for testing purpose) (Test case created)
* Add reranking
* Include citations in response on UI
* Ingest remaining docs in DB
* Update architecture flow diagram and system design to show tools for event driven flow (redis, celery, watchdog etc.)



## Artifacts to maintain for documentation -
* Sequence diagram (refer https://ranjankumar.in/why-asynchrSet up API for retrievalonous-processing-queues-are-the-backbone-of-agentic-ai )
* HLD diagram
* System design
* Written document to defend architectural choices made or describing requirements and the development approach
* Quantifiable outcome - latency, cost, throughput, RAG quality - retrieval and generation eval metrics








