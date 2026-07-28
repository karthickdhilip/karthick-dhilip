## Plan: Conversational Analytics Capstone

Build a devcontainer-based, open-source conversational analytics bot for customer and order data. The recommended approach is a Python + Ollama + SQLite + Streamlit solution where users ask natural-language business questions, the system identifies intent/entities, builds safe read-only SQL, queries a container-local customer/order database, and returns formatted insights. The backend, frontend, database, Ollama service, and all downloaded models must run inside the devcontainer, not on the host machine. The host machine should only provide Docker Desktop, VS Code, and the Dev Containers extension. This covers the business problem, business value, technical architecture, open-source-only requirement, model comparison, RAG quality, prompt engineering, testing, demo, and documentation rubric.

**Recommended Tools**

| Area | Tool | Why |
|---|---|---|
| Runtime boundary | VS Code devcontainer | Keeps backend, frontend, database, Ollama service, and model files inside the containerized environment |
| Containerized LLM runtime | Ollama inside devcontainer | Preferred by guideline, runs models in the devcontainer, no paid/proprietary API |
| Model 1 | Mistral 7B Instruct | Strong instruction-following, good local model candidate |
| Model 2 | Phi-3 Mini or Qwen2.5 7B Instruct | Good comparator for accuracy, latency, memory, and use-case fit |
| Backend language | Python | Best fit for AI, data, evaluation, and fast prototyping |
| Frontend/demo UI | Streamlit inside devcontainer | Fastest way to build a working chat demo and expose it through devcontainer port forwarding |
| Database | SQLite inside devcontainer workspace | Lightweight, container-local, reproducible for capstone demo |
| Data generation | Faker + pandas | Creates synthetic customer/order data without privacy risk |
| SQL/data access | SQLAlchemy | Safer structured database access |
| RAG/retrieval | sentence-transformers + FAISS or Chroma | Open-source local retrieval for schema, glossary, and metric definitions |
| API layer, optional | FastAPI | Useful if you want backend APIs separate from UI |
| Testing | pytest | Unit and integration tests |
| Code quality | ruff, black, mypy optional | Python quality and structure rubric |
| Documentation | Markdown report/docs | Required final deliverables |

**Steps**

1. **Finalize scope**
   - Build a chatbot for customer and order analytics.
   - Support questions like:
     - “How many orders were created yesterday?”
     - “What is the total order amount today?”
     - “Top customers by revenue”
     - “Show pending orders for customer X”
   - Include follow-up questions like “What about last week?” or “Show top 5 instead.”
   - Do not use company data, confidential data, customer data, or proprietary documents.

2. **Set up devcontainer project**
  - Install only Docker Desktop, VS Code, and the VS Code Dev Containers extension on the host machine.
  - Create a `.devcontainer` configuration that installs Python dependencies, SQLite tooling, Streamlit, and Ollama inside the container.
   - Install Streamlit, pandas, SQLAlchemy, Faker, pytest, ruff, black, Ollama client library, sentence-transformers, and FAISS/Chroma.
  - Pull at least two models for comparison from inside the devcontainer.
  - Run all project commands from the devcontainer terminal, including data generation, database loading, backend services, frontend demo, model serving, tests, and evaluation.

3. **Create synthetic dataset**
   - Generate customers, orders, order items, products, and payments.
   - Include realistic fields:
     - customer name
     - region
     - order date
     - order status
     - product category
     - quantity
     - unit price
     - discount
     - order amount
   - Load the generated data into SQLite.
   - Document that the data is synthetic and contains no private/customer/company data.

4. **Design database schema**
   - Tables:
     - `customers`
     - `orders`
     - `order_items`
     - `products`
     - `payments`
   - Add indexes on common filter fields like `order_date`, `customer_id`, `status`, and `region`.
   - Seed fixed data so tests and evaluation are reproducible.

5. **Build chatbot pipeline**
   - User enters a natural-language query.
   - RAG retrieves relevant schema, glossary, and metric definitions.
   - LLM extracts:
     - intent
     - metric
     - date range
     - filters
     - grouping/ranking
   - Application maps that structured output to safe SQL templates.
   - SQLite executes read-only query.
   - Response formatter converts the result into a friendly business answer.

6. **Add guardrails**
   - Allow only read-only queries.
   - Use predefined SQL templates instead of letting the model generate unrestricted SQL.
   - Reject unrelated, unsafe, or unsupported questions.
   - Add role-based access:
     - analyst: aggregate metrics only
     - manager: regional/customer summaries
     - admin: broader analytics access

7. **Add RAG for rubric coverage**
   - Use RAG for:
     - database schema definitions
     - metric definitions
     - business glossary
     - sample approved query patterns
   - Evaluate retrieval using:
     - Recall@k
     - MRR
   - This directly covers “RAG Design & Retrieval Quality.”

8. **Prompt engineering**
   - Test at least three prompt strategies:
     - zero-shot
     - few-shot
     - chain-of-thought-style internal reasoning, without exposing reasoning in the final answer
   - Document:
     - prompt version
     - sample input
     - output quality
     - observed issues
     - improvement made
   - Keep final production prompt deterministic with low temperature.

9. **Model comparison**
   - Compare at least two models, for example:
     - Mistral 7B Instruct
     - Phi-3 Mini or Qwen2.5 7B Instruct
   - Score them on:
     - accuracy
     - latency
     - memory/compute cost
     - model size
     - use-case fit
   - Use a weighted scoring table.
   - Recommended final choice:
     - **Mistral 7B Instruct** if local hardware can run it comfortably.
     - **Phi-3 Mini** if the machine has limited RAM/CPU resources.

10. **Build demo**
   - Use Streamlit chat UI.
   - Show:
     - user input
     - bot answer
     - interpreted intent/entities
     - SQL summary or generated query
     - role-based access behavior
   - Demo cases should include:
     - normal query
     - date filter
     - top customers
     - follow-up question
     - unsupported query
     - restricted-access query

11. **Testing and evaluation**
   - Add pytest tests for:
     - synthetic data generation
     - SQL query builder
     - date parsing
     - role-based access
     - response formatting
   - Add integration tests with fixed sample questions and expected answers.
   - Add evaluation scripts for:
     - model comparison
     - retrieval quality
     - final answer correctness
     - latency

12. **Prepare final documentation**
   Your final report should include all required sections:
   - Problem Statement
   - Dataset Source
   - Model Comparison
   - Selection Justification with scoring
   - Demo Results
   - Limitations & Future Work
   - Documentation of Prompts Used

**Suggested Project Structure**

```text
conversational-analytics-chatbot/
  .devcontainer/
    devcontainer.json
    Dockerfile
  README.md
  requirements.txt
  app.py
  data/
    synthetic/
    analytics.db
  src/
    data/
      generate_synthetic_data.py
      load_sqlite.py
    llm/
      ollama_client.py
    retrieval/
      schema_retriever.py
    nlp/
      intent_parser.py
    query/
      query_builder.py
    app/
      chat_service.py
      response_formatter.py
    security/
      access_control.py
  evaluation/
    model_comparison.py
    retrieval_eval.py
    sample_questions.json
    results/
  docs/
    final_report.md
    model_selection.md
    prompt_engineering.md
    architecture.md
    demo_script.md
  tests/
    test_query_builder.py
    test_access_control.py
    test_chat_service.py
```

**Guideline Coverage**

| Guideline | How the plan covers it |
|---|---|
| Containerized execution | Backend, frontend, SQLite database, Ollama service, and model files all run inside the devcontainer |
| Open-source models only | Ollama inside devcontainer with Mistral/Phi/Qwen models |
| No proprietary APIs | No OpenAI, Gemini, Azure OpenAI, or hosted closed endpoint |
| Recommended local tools | Ollama primary, installed and executed inside the devcontainer |
| Model selection justification | Compare at least two models with scoring |
| Dataset restrictions | Synthetic Faker data or public dataset only |
| Prompt engineering | Document zero-shot, few-shot, and reasoning-style prompt variants |
| Documentation deliverables | Final report includes all required sections |
| Demo requirements | Streamlit live demo showing input/output/model behavior/edge cases |
| RAG quality | Schema/glossary retrieval with Recall@k and MRR |
| Python code quality | pytest, ruff, black, clean modular structure |
| Testing & reliability | Unit, integration, evaluation, and manual demo checks |
| Engineering trade-offs | Document choices like SQLite vs PostgreSQL, Streamlit vs React, Mistral vs Phi |

**Recommended Execution Order**

1. Devcontainer setup with Ollama installed inside the container.
2. Synthetic data generation and SQLite loading inside the devcontainer.
3. Basic Streamlit chat UI running inside the devcontainer with port forwarding.
4. SQL query templates for common business questions.
5. LLM-based intent/entity extraction.
6. RAG over schema and glossary.
7. Guardrails and role-based access.
8. Model comparison.
9. Prompt engineering experiments.
10. Tests and evaluation scripts.
11. Final documentation and demo walkthrough.
