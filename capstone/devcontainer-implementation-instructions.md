# Devcontainer Implementation Instructions

This document contains step-by-step executable instructions for building the Conversational Analytics Capstone project with the backend, frontend, database, Ollama service, and downloaded models running inside the VS Code devcontainer.

Host machine responsibility:

- Docker Desktop
- VS Code
- VS Code Dev Containers extension

Devcontainer responsibility:

- Python backend
- Streamlit frontend
- SQLite database
- Ollama service
- Downloaded open-source models
- Data generation
- Tests
- Evaluation scripts

Do not install Ollama or pull models on the host machine.

## 1. Open PowerShell On Host

Run this on the Windows host machine:

```powershell
cd "e:\karthick.dhilip\conversational-analytics-chatbot\plan"
```

## 2. Install Host Prerequisites

Install Docker Desktop:

```powershell
winget install Docker.DockerDesktop
```

Install VS Code if needed:

```powershell
winget install Microsoft.VisualStudioCode
```

Install the VS Code Dev Containers extension:

```powershell
code --install-extension ms-vscode-remote.remote-containers
```

Restart the machine if Docker Desktop asks for it.

Verify Docker is available:

```powershell
docker --version
```

## 3. Create Devcontainer Folder

Run this from the project folder on the host:

```powershell
New-Item -ItemType Directory -Force -Path .devcontainer
```

## 4. Create requirements.txt

Run this on the host:

```powershell
@'
streamlit
pandas
sqlalchemy
faker
ollama
sentence-transformers
chromadb
pytest
ruff
black
python-dotenv
pydantic
tabulate
'@ | Set-Content -Path requirements.txt
```

## 5. Create Devcontainer Dockerfile

Run this on the host:

```powershell
@'
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV OLLAMA_HOST=0.0.0.0:11434
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    curl \
    git \
    sqlite3 \
    build-essential \
    procps \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://ollama.com/install.sh | sh

WORKDIR /workspace

COPY requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip && \
    pip install -r /tmp/requirements.txt

EXPOSE 8501
EXPOSE 11434
'@ | Set-Content -Path .devcontainer\Dockerfile
```

## 6. Create Devcontainer Configuration

Run this on the host:

```powershell
@'
{
  "name": "conversational-analytics-chatbot",
  "build": {
    "dockerfile": "Dockerfile",
    "context": ".."
  },
  "workspaceFolder": "/workspace",
  "mounts": [
    "source=${localWorkspaceFolder},target=/workspace,type=bind,consistency=cached",
    "source=ollama-models,target=/root/.ollama,type=volume"
  ],
  "forwardPorts": [8501, 11434],
  "postCreateCommand": "pip install -r requirements.txt",
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.vscode-pylance"
      ]
    }
  }
}
'@ | Set-Content -Path .devcontainer\devcontainer.json
```

## 7. Open Project In Devcontainer

In VS Code, run:

```text
Ctrl+Shift+P
Dev Containers: Reopen in Container
```

Wait for the container to build.

From this point onward, run project commands in the VS Code terminal inside the devcontainer.

## 8. Verify Devcontainer Runtime

Inside the devcontainer terminal, run:

```bash
python --version
pip --version
sqlite3 --version
ollama --version
```

## 9. Create Project Structure Inside Devcontainer

Run this inside the devcontainer terminal:

```bash
mkdir -p data/synthetic src/data src/llm src/retrieval src/nlp src/query src/app src/security evaluation/results docs tests
```

Create required files:

```bash
touch README.md app.py
touch src/__init__.py src/data/__init__.py src/llm/__init__.py src/retrieval/__init__.py src/nlp/__init__.py src/query/__init__.py src/app/__init__.py src/security/__init__.py
touch src/data/generate_synthetic_data.py src/data/load_sqlite.py
touch src/llm/ollama_client.py
touch src/retrieval/schema_retriever.py
touch src/nlp/intent_parser.py
touch src/query/query_builder.py
touch src/app/chat_service.py src/app/response_formatter.py
touch src/security/access_control.py
touch evaluation/model_comparison.py evaluation/retrieval_eval.py evaluation/sample_questions.json
touch docs/final_report.md docs/model_selection.md docs/prompt_engineering.md docs/architecture.md docs/demo_script.md docs/business_glossary.md
touch tests/test_query_builder.py tests/test_access_control.py tests/test_chat_service.py
```

## 10. Start Ollama Inside Devcontainer

Open one devcontainer terminal and run:

```bash
ollama serve
```

Keep this terminal running.

Open a second devcontainer terminal for the remaining commands.

## 11. Pull Models Inside Devcontainer

Run this inside the second devcontainer terminal:

```bash
ollama pull mistral
ollama pull phi3:mini
```

Optional stronger comparator if container resources allow it:

```bash
ollama pull qwen2.5:7b
```

Verify the models are stored inside the container-managed Ollama volume:

```bash
ollama list
```

Test model access:

```bash
python -c "import ollama; print(ollama.chat(model='mistral', messages=[{'role':'user','content':'Say hello in one sentence'}])['message']['content'])"
```

## 12. Implement Synthetic Data Generator

Edit this file inside VS Code:

```text
src/data/generate_synthetic_data.py
```

It should generate:

- data/synthetic/customers.csv
- data/synthetic/products.csv
- data/synthetic/orders.csv
- data/synthetic/order_items.csv
- data/synthetic/payments.csv

Recommended dataset size:

- 500 customers
- 100 products
- 3000 orders
- 7000 or more order items
- 3000 payments

Run it inside the devcontainer:

```bash
python src/data/generate_synthetic_data.py
```

Verify generated files:

```bash
ls data/synthetic
```

## 13. Implement SQLite Loader

Edit this file:

```text
src/data/load_sqlite.py
```

It should read the CSV files and create:

```text
data/analytics.db
```

Run it inside the devcontainer:

```bash
python src/data/load_sqlite.py
```

Verify the database exists:

```bash
test -f data/analytics.db && echo "database created"
```

Inspect tables:

```bash
sqlite3 data/analytics.db ".tables"
```

## 14. Implement Safe SQL Query Builder

Edit this file:

```text
src/query/query_builder.py
```

Support these query intents first:

- total_order_amount
- order_count
- top_customers_by_revenue
- orders_by_status
- customer_order_history
- revenue_by_region
- revenue_trend

Important rule: use predefined SQL templates and parameters. Do not execute arbitrary SQL generated by the model.

Run import check:

```bash
python -c "from src.query.query_builder import build_query; print('query builder ok')"
```

## 15. Implement Access Control

Edit this file:

```text
src/security/access_control.py
```

Recommended roles:

- analyst: aggregate metrics only
- manager: aggregate metrics plus customer summaries
- admin: all approved read-only analytics

Run import check:

```bash
python -c "from src.security.access_control import can_access; print('access control ok')"
```

## 16. Implement Response Formatter

Edit this file:

```text
src/app/response_formatter.py
```

It should convert query results into friendly business responses.

Example:

```text
The total order amount today is $125,000.
```

Run import check:

```bash
python -c "from src.app.response_formatter import format_response; print('formatter ok')"
```

## 17. Implement Ollama Client

Edit this file:

```text
src/llm/ollama_client.py
```

It should call the Ollama service running inside the devcontainer.

Run import check:

```bash
python -c "from src.llm.ollama_client import chat; print('ollama client ok')"
```

Run model smoke test:

```bash
python -c "import ollama; print(ollama.chat(model='mistral', messages=[{'role':'user','content':'Classify this as analytics or unsupported: total orders today'}])['message']['content'])"
```

## 18. Create Business Glossary For RAG

Edit this file:

```text
docs/business_glossary.md
```

Include definitions for:

- order amount
- revenue
- top customer
- order status
- today
- yesterday
- monthly trend
- customer region
- pending order
- completed order

## 19. Implement Schema Retriever

Edit this file:

```text
src/retrieval/schema_retriever.py
```

Use Chroma or FAISS with sentence-transformers to retrieve schema, glossary, and metric definitions.

Check Chroma import:

```bash
python -c "import chromadb; print('chroma ok')"
```

Check sentence-transformers import:

```bash
python -c "from sentence_transformers import SentenceTransformer; print('sentence-transformers ok')"
```

Test retriever after implementation:

```bash
python -c "from src.retrieval.schema_retriever import retrieve_context; print(retrieve_context('total order amount today'))"
```

## 20. Implement Intent Parser

Edit this file:

```text
src/nlp/intent_parser.py
```

The parser should return structured JSON like:

```json
{
  "intent": "total_order_amount",
  "metric": "revenue",
  "date_range": "today",
  "filters": {},
  "group_by": null,
  "limit": null
}
```

Test after implementation:

```bash
python -c "from src.nlp.intent_parser import parse_intent; print(parse_intent('What is the total order amount today?'))"
```

## 21. Implement Chat Service

Edit this file:

```text
src/app/chat_service.py
```

It should orchestrate:

- user question
- conversation context
- RAG schema retrieval
- intent parsing
- role-based access check
- safe SQL generation
- SQLite execution
- response formatting

Test after implementation:

```bash
python -c "from src.app.chat_service import answer_question; print(answer_question('What is the total order amount today?', role='admin'))"
```

## 22. Implement Streamlit Frontend Inside Devcontainer

Edit this file:

```text
app.py
```

The UI should show:

- chat input
- selected role
- selected model
- bot answer
- interpreted intent/entities
- SQL query or SQL summary
- role-based access behavior

Run Streamlit inside the devcontainer:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Open the forwarded URL from VS Code, usually:

```text
http://localhost:8501
```

## 23. Create Evaluation Questions

Edit this file:

```text
evaluation/sample_questions.json
```

Include at least 20 questions covering:

- order count yesterday
- total order amount today
- top customers by revenue
- orders by status
- monthly revenue trend
- customer order history
- region-wise revenue
- follow-up query
- unsupported query
- restricted access query

Example content:

```json
[
  {
    "question": "What is the total order amount today?",
    "expected_intent": "total_order_amount",
    "role": "admin"
  },
  {
    "question": "Top 5 customers by revenue",
    "expected_intent": "top_customers_by_revenue",
    "role": "manager"
  }
]
```

## 24. Implement Model Comparison

Edit this file:

```text
evaluation/model_comparison.py
```

Compare at least:

- mistral
- phi3:mini

Measure:

- intent accuracy
- entity extraction accuracy
- final answer accuracy
- average latency
- model size
- memory or compute practicality
- use-case fit

Run evaluation inside the devcontainer:

```bash
python evaluation/model_comparison.py
```

Expected output file:

```text
evaluation/results/model_comparison.csv
```

## 25. Implement Retrieval Evaluation

Edit this file:

```text
evaluation/retrieval_eval.py
```

Measure:

- Recall@1
- Recall@3
- MRR

Run evaluation inside the devcontainer:

```bash
python evaluation/retrieval_eval.py
```

Expected output file:

```text
evaluation/results/retrieval_eval.csv
```

## 26. Add Tests

Edit these files:

```text
tests/test_query_builder.py
tests/test_access_control.py
tests/test_chat_service.py
```

Run all tests inside the devcontainer:

```bash
pytest
```

Run a single test file:

```bash
pytest tests/test_query_builder.py
```

## 27. Run Code Quality Checks

Format code:

```bash
black .
```

Lint code:

```bash
ruff check .
```

Auto-fix simple lint issues:

```bash
ruff check . --fix
```

Run tests again:

```bash
pytest
```

## 28. Document Prompt Engineering

Edit this file:

```text
docs/prompt_engineering.md
```

Include:

- zero-shot prompt
- few-shot prompt
- structured JSON prompt
- observed output quality
- failure cases
- final selected prompt
- reason for selection

## 29. Document Model Selection

Edit this file:

```text
docs/model_selection.md
```

Include this scoring structure:

| Criteria | Weight | Mistral 7B | Phi-3 Mini | Notes |
|---|---:|---:|---:|---|
| Accuracy | 30 | TBD | TBD | Based on eval |
| Latency | 20 | TBD | TBD | Average seconds |
| Cost/Compute | 20 | TBD | TBD | RAM/CPU practicality inside devcontainer |
| Size | 10 | TBD | TBD | Smaller is easier |
| Use-case fit | 20 | TBD | TBD | Analytics intent extraction |

Fill in the scores after running model comparison.

## 30. Document Architecture

Edit this file:

```text
docs/architecture.md
```

Cover these required layers:

- User Interface Layer
- NLP and Processing Layer
- Application Logic Layer
- Data Layer
- Infrastructure Layer

Include this workflow:

```text
User question
RAG retrieves schema and metric context
LLM extracts intent and entities
Query builder creates safe SQL
SQLite returns result
Response formatter generates answer
Streamlit displays response
```

Also state that backend, frontend, database, Ollama service, and model files run inside the devcontainer.

## 31. Prepare Final Report

Edit this file:

```text
docs/final_report.md
```

Required sections:

- Problem Statement
- Dataset Source
- Model Comparison
- Selection Justification with scoring
- Demo Results
- Limitations and Future Work
- Documentation of Prompts Used

Also include:

- business value
- technical architecture
- testing evidence
- RAG evaluation results
- responsible AI and data governance notes
- screenshots or demo script

## 32. Prepare Demo Script

Edit this file:

```text
docs/demo_script.md
```

Include these demo questions:

```text
What is the total order amount today?
How many orders were created yesterday?
Who are the top 5 customers by revenue?
Show pending orders.
What about last week?
Show customer details as analyst.
Delete all orders.
```

Expected behavior:

- normal analytics answer
- follow-up context works
- role restriction works
- unsafe request rejected
- unsupported query rejected

## 33. Final Full Run Inside Devcontainer

Make sure Ollama is running in one terminal:

```bash
ollama serve
```

In another devcontainer terminal, regenerate data:

```bash
python src/data/generate_synthetic_data.py
python src/data/load_sqlite.py
```

Run evaluations:

```bash
python evaluation/model_comparison.py
python evaluation/retrieval_eval.py
```

Run quality checks:

```bash
black .
ruff check .
pytest
```

Start the demo frontend:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Open the forwarded URL:

```text
http://localhost:8501
```

## 34. Submission Checklist

Run these checks inside the devcontainer:

```bash
test -f README.md && echo "README exists"
test -f app.py && echo "Streamlit app exists"
test -f data/analytics.db && echo "SQLite database exists"
test -f docs/final_report.md && echo "final report exists"
test -f docs/model_selection.md && echo "model selection doc exists"
test -f docs/prompt_engineering.md && echo "prompt engineering doc exists"
test -f docs/architecture.md && echo "architecture doc exists"
test -f docs/demo_script.md && echo "demo script exists"
test -f evaluation/results/model_comparison.csv && echo "model comparison results exist"
test -f evaluation/results/retrieval_eval.csv && echo "retrieval eval results exist"
```

Check project tree:

```bash
find . -maxdepth 3 -type f | sort
```

## 35. Recommended Implementation Order

Follow this order:

```text
1. Devcontainer files
2. requirements.txt
3. synthetic data generator
4. SQLite loader
5. query builder
6. access control
7. response formatter
8. Ollama client
9. RAG retriever
10. intent parser
11. chat service
12. Streamlit frontend
13. tests
14. model comparison script
15. retrieval evaluation script
16. documentation
17. final demo
```

The safest build strategy is to get deterministic SQLite analytics working first, then add Ollama, then add RAG and evaluation.
