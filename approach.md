# SHL Conversational Agent - Approach Document

## 1. Design Choices & Architecture

### Large-Context LLM vs. Chunked RAG
The traditional approach for creating an intelligent conversational agent over a product catalog is to index the catalog items using a vector database (like FAISS, Chroma, or pgvector) and perform Retrieval-Augmented Generation (RAG). However, RAG often struggles with conversational precision:
- **Recall Issues:** Chunking product catalogs can lead to missing vital facts if the embedding doesn't perfectly match the user's vague query.
- **Comparison Queries:** "What is the difference between X and Y?" often fails in standard RAG because retrieving exactly the full contexts of X and Y requires specialized multi-hop retrieval or exact term matching.

**Our Approach: Agentic Retrieval via In-Context Learning**
Given that the `catalogue.json` for "Individual Test Solutions" is roughly 300KB, it easily fits within the context window of modern LLMs (e.g., Gemini 1.5/2.5 Flash, which supports 1M+ tokens).
- We inject the entire catalog directly into the system prompt.
- This entirely bypasses the need for vector stores, ensuring **perfect recall**. The LLM acts as a reasoning engine over the complete dataset.
- This guarantees the model can compare items accurately and refine lists without relying on complex vector search heuristics.

### State Management & Endpoint Design
The requirements state that the API must be stateless, with the client sending the entire conversation history in each `POST /chat` request.
- **FastAPI** handles the REST endpoints efficiently.
- Pydantic models validate the incoming `messages` array and strictly enforce the output schema.
- We rely on the LLM to manage conversational state (clarifying vs. recommending) purely based on the message sequence.

### Structured Outputs
To pass the strict schema requirements of the evaluator, we utilize Gemini's `response_schema` feature. This forces the model to output valid JSON matching the exact required schema: `reply` (string), `recommendations` (array of objects with `name`, `url`, `test_type`), and `end_of_conversation` (boolean).
- We defined `test_type` as a derivation from the primary `keys` array (e.g., 'K' for Knowledge & Skills, 'P' for Personality & Behavior).

## 2. Prompt Design

The system instruction acts as the primary orchestrator of the agent's behavior. Key elements of the prompt include:
1. **Persona & Guardrails:** Instructions to act professionally, strictly stay in scope, and politely refuse prompt injections or out-of-scope requests (e.g., legal or general hiring advice).
2. **Behavioral Triggers:**
   - *Clarify:* "Clarify vague queries. 'I am hiring a Java developer' is not enough... Ask for seniority level..."
   - *Recommend & Refine:* "Recommend between 1 and 10 assessments once you have enough context."
3. **Data Grounding:** The complete JSON catalog is appended. The model is explicitly instructed that every URL and test name MUST come exactly from the catalog data.

## 3. Evaluation & Iteration

### What Didn't Work
- **Naive JSON Prompting:** Initially, relying solely on text-based instructions for JSON formatting resulted in occasional markdown-wrapped responses (e.g., ````json ... ````). This broke the JSON parsing pipeline.
  - *Fix:* Integrated `response_mime_type="application/json"` and `response_schema` using the native Gemini API to enforce strict object structures.

### Measuring Improvement
- **Trace Replay:** We manually stepped through the public traces (e.g., `C1.md` through `C10.md`). By comparing the agent's outputs to the expected trace behavior:
  - We verified the agent refuses to recommend on Turn 1 if the query is vague.
  - We confirmed it returns exactly the keys required by the evaluator without omitting fields.
  - We ensured the `test_type` string is cleanly extracted from the catalog's `keys` property.

## 4. Resource Usage
- **Framework:** FastAPI for routing, Uvicorn for serving.
- **LLM:** Google GenAI (Gemini 2.5 Flash) for processing logic and JSON generation.
- **AI Coding Assistance:** Used advanced agentic coding tools to quickly scaffold the FastAPI application, write Pydantic models, and construct the system prompts.
