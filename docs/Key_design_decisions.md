
# Given Environment Specification
* Compute - Apple Silicon M1 
* RAM - 16 GB
* 


# Ingestion 

## Document parsing

* This is for a RAG pipeline handling potentially scanned PDFs and embedded diagrams containing text. 
`Docling` and `Unstructured` are viable choices. 
* Other parsing libraries like `PyPDF2` and `pdfplumber` cannot handle scanned documents out of the box and also cannot to parse embedded text from diagrams or image blocks.

### Why choose Docling?
Docling uses modern, end-to-end deep learning visual layout models (TableFormer and layout segmenters) developed by IBM Research.
* Diagram and Scanned Text Handling: Docling automatically flags images, figures, and scanned pages. It pushes them through its layout engine and a built-in OCR pipeline (using EasyOCR or Tesseract) to extract embedded text from diagrams while preserving where that text lives relative to the document hierarchy. 
* Structure-Aware Chunking: For RAG, chunks must retain context. Docling converts documents natively into a unified, clean Markdown hierarchy. This guarantees that text extracted from a diagram is anchored under the correct heading rather than floating as isolated text blocks.

### Why not Unstructured?
`Unstructured` relies heavily on a combination of rule-based logic and layout models (like Detectron2 or YOLOX) via its `hi_res` strategy.
* It'd be useful if the diagrams need Visual-RAG (where you crop the diagram image, embed the image using a multimodal model like CLIP or a Vision-LLM, and store the image bytes alongside the text. This was not required in this application as of now.
* **The Downside:** Running Unstructured's high-resolution AI parsing locally has a massive dependency footprint and demands significant CPU/GPU compute compared to Docling's streamlined architecture.



## LLM choice for generation
* Chose Qwen 3 (7B quantized variant) over LLama 3.2
* While both Meta's Llama 3 family and Alibaba's Qwen 3 family offer exceptional models in the 7B–8B parameter range, Qwen 3 has specific architectural advantages for your exact project


| Feature Selection Factor	                                                                                                           | Llama 3 (8B variant)	                                                                                          | Qwen 3 (7B / 8B variant)	                                                          | Winner for Your Project                    |
|-------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|--------------------------------------------|
| VRAM Footprint (4-bit)	                                                                                                             | ~5.0 – 5.5 GB	                                                                                                 | ~4.8 – 5.3 GB	                                                                     | Qwen 3 (Slightly leaner on RAM)            |
| Structured PDF Data	                                                                                                                | Moderate parsing comprehension                                                                                 | 	Excellent table and chart extraction	                                             | Qwen 3 (Better for guidelines/policies)    |
| License Flexibility	| Meta Community License	| Apache 2.0 (Completely unrestricted)	| Qwen 3 (Zero commercial headaches)         |
|  Ecosystem & Tooling	| Massive community footprint	| Fully native first-class Ollama support	| Tie (Both drop seamlessly into LlamaIndex) |

### 1. Superior Extraction of Policy & Guideline Layouts

Agricultural guidelines are packed with regulatory dense lists, technical parameters, and structured requirements. Qwen 3 models consistently score higher on benchmarks for structured data extraction, logical reasoning, and programmatic text parsing than equivalent Llama 3 versions. It is significantly better at referencing specific clauses from the document segments passed to it by LlamaIndex.

### 2. Native Multi-Step "Thinking" Mode

If you use the Qwen 3 Thinking variants via Ollama, the model possesses a toggleable reasoning layer. When a farmer asks a complex question (e.g., matching a crop disease symptom to a specific policy rule), the model "thinks" step-by-step through the retrieved document text before spitting out an answer, greatly reducing hallucinations.

### 3. True Multilingual Terminology Support

Farming and agricultural policies frequently feature localized terms, crop names, or technical compound words. While Llama 3 is heavily trained on English-centric corpora, Qwen 3 natively supports over **30+** languages and localized technical frameworks, making it much more robust if your data references unique regional farming terms.


## Framework choice for local inference and LLM serving:

### Why choose Ollama over vLLM?
**16GB memory wall in local**
 * **Ollama is "Pay-As-You-Go":** Ollama allocates memory dynamically. If you load a 4-bit quantized 7B/8B model, it takes up roughly 4.8 to 5.2 GB of RAM. When it sits idle for 5 minutes, it completely flushes the model from your RAM, handing the memory back to your local machine so you can browse the web or run your Docling scripts smoothly.
 * **vLLM Pre-allocates VRAM:** By default, vLLM is aggressively designed for server GPUs (like NVIDIA H100s). When it spins up, it greedily claims ~90% of available VRAM immediately to allocate its KV-cache paging system.
  On a local machine (E.g., laptop) where the RAM is shared with OS and your display, vLLM leaving only couple of GBs for the rest of your computer causes severe system swapping.

**Model Formats & Quantization (GGUF vs. Safetensors)**
  * vLLM Targets High-Precision (Safetensors): vLLM is built to load unquantized Hugging Face models at full 16-bit weight precision (FP16/BF16). A standard 8B model at FP16 requires 16 GB of VRAM just to store the weights—leaving zero bytes for context tokens or system operations. 
  * Ollama Targets Heavy Compression (GGUF): Ollama uses highly optimized GGUF formats with aggressive quantization. This compresses the mathematical size of the models by 75% while retaining 95%+ of the reasoning quality, allowing models to fit into consumer laptops.

**Single-User Chat vs. Multi-User Crowds**
* vLLM is an Enterprise Workhorse: vLLM relies on advanced concepts like PagedAttention and Continuous Batching. These features keep a data center GPU active when hundreds of farmers are querying a web app simultaneously. For one developer sitting at a Mac testing prompts, these features add massive computational overhead for zero gain.
* Ollama is a Developer Standalone Tool: It acts as an automated wrapper over llama.cpp. It optimizes low-latency, single-user generation threads perfectly tailored to the Apple Silicon hardware layout


### When to Use Which?

* Choose Ollama: 
  * You want to quickly spin up an open-source model on your laptop, desktop, or local workstation. 
  * You are testing out prompts, building a local agent, or running a single-user workflow. 
  * You prefer zero-friction installation and a pre-packaged GGUF model ecosystem.
* Choose vLLM:
  * You are deploying an API or SaaS application meant to serve multiple users or concurrent AI agents at the same time. 
  * You have access to server-class GPUs and need maximum hardware utilization, low latency, and high throughput. 
  * Tip: Many developers prototype their app locally using Ollama and seamlessly switch the base URL/client to vLLM when deploying to production, as both support OpenAI-compatible APIs.

## Reranker choice for retrieval refinement

### Why choose BGE Reranker over Qwen3 Reranker?

The BGE (BAAI General Embedding) Reranker Base model was selected over Qwen3-based rerankers for several key reasons:

| Selection Factor | Qwen3 Reranker | BGE Reranker Base | Winner |
|------------------|----------------|-------------------|--------|
| Model Size | ~1B+ parameters | ~278M parameters | BGE (Lighter) |
| Inference Speed | Slower due to larger size | Faster inference | BGE |
| Memory Footprint | Higher RAM/VRAM usage | Lower memory footprint | BGE |
| RAG-Specific Optimization | General-purpose | Specifically trained for reranking | BGE |
| Cross-Encoder Architecture | Yes | Yes | Tie |
| Local Deployment Feasibility | Challenging on 16GB RAM | Feasible on 16GB RAM | BGE |

### Key Advantages of BGE Reranker Base

1. **Resource Efficiency**: At ~278M parameters, BGE Reranker Base is significantly lighter than Qwen3 rerankers, making it suitable for local deployment on constrained hardware (16GB RAM MacBook M1).

2. **RAG-Optimized Training**: BGE models are specifically trained on large-scale retrieval-augmented generation datasets, making them highly effective at ranking retrieved chunks for RAG applications.

3. **Cross-Encoder Architecture**: Uses a cross-encoder approach that jointly encodes the query and document pair, providing more accurate relevance scores than bi-encoder models.

4. **Proven Performance**: BGE rerankers consistently achieve state-of-the-art results on benchmark datasets like MS MARCO and BEIR, demonstrating strong retrieval quality improvements.

5. **Easy Integration**: Seamlessly integrates with LlamaIndex's reranking pipeline and can be loaded via Hugging Face transformers without complex setup.

### Reranking Pipeline Flow

The reranker operates after hybrid search retrieval:
1. Weaviate returns top-k chunks (e.g., 15) from BM25 + HNSW hybrid search
2. BGE Reranker re-scores these chunks based on query-document relevance
3. Top reranked chunks (e.g., 5) are passed to the LLM for response generation

This two-stage approach improves retrieval precision while maintaining acceptable latency for local deployment.

## Streaming Response Implementation

The application provides real-time streaming responses for chat sessions to improve user experience by displaying tokens as they are generated, rather than waiting for the complete response.

### Implementation Details

- **Framework**: [FastAPI StreamingResponse](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)
- **Method**: Server-Sent Events (SSE) pattern using async generators
- **Endpoint**: `POST /chat/sessions/{session_id}/stream`
- **Media Type**: `text/plain`

### How It Works

1. **Async Generator Pattern**: The conversation service uses an async generator (`async for token in service.process_query()`) that yields tokens as they are generated by the LLM.

2. **Token Flow**:
   - User query → FastAPI backend → Conversation service
   - Service retrieves context via hybrid search + reranking
   - LLM generates response tokens asynchronously
   - Tokens are yielded one by one through the generator
   - FastAPI's `StreamingResponse` wraps the generator and streams tokens to the client

3. **Error Handling**: If streaming fails, an error message is yielded to the stream to inform the user without breaking the connection.

### Advantages of Streaming

- **Reduced Perceived Latency**: Users see response immediately as tokens appear, improving perceived responsiveness
- **Better UX for Long Responses**: Users can start reading while the LLM continues generating
- **Real-Time Feedback**: Users can interrupt or stop generation if the response is going in the wrong direction
- **Resource Efficiency**: No need to buffer entire response in memory before sending

### Technical Choice: FastAPI StreamingResponse vs WebSockets

FastAPI's `StreamingResponse` with async generators was chosen over WebSockets for this application because:

| Factor | StreamingResponse (SSE) | WebSockets | Choice |
|--------|------------------------|------------|--------|
| Complexity | Simple HTTP-based | Requires connection management | StreamingResponse |
| Bidirectional | Unidirectional (server → client) | Full duplex | StreamingResponse (sufficient) |
| Browser Support | Native via EventSource/fetch | Requires WebSocket client | StreamingResponse |
| State Management | Stateless per request | Persistent connection state | StreamingResponse |
| Scalability | Easier to scale horizontally | Connection pooling required | StreamingResponse |

Since the chat flow is primarily unidirectional (server streaming response to client after receiving a query), the simpler HTTP-based streaming approach is sufficient and more maintainable.

## Weaviate for Hybrid Search