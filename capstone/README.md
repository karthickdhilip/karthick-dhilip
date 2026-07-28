# Conversational Analytics Chatbot

This capstone project is a proof of concept for an AI-powered conversational analytics bot over customer, order, product, payment, and revenue data. It lets business users ask natural-language questions and receive readable analytics answers backed by safe SQL queries over a local SQLite database.

The broader problem statement and capstone guidelines are documented in `docs/capstone_project_details.pdf` and `docs/capstone_project_guidelines_document.pdf`. This README focuses on what the project does, how it is built, and how to run it locally.

## Business Problem And Value

Business teams often depend on technical users or predefined reports to answer simple operational questions such as order count, revenue by region, top customers, or order status. This slows decision-making and limits self-service analytics.

This proof of concept addresses that gap by providing a conversational interface that translates natural-language business questions into controlled analytics queries. The business value is faster access to customer and order insights, reduced dependency on manual SQL/reporting, and a safer path to self-service analytics through role-based access and read-only query templates.

## Key Capabilities

- Ask natural-language analytics questions through a Streamlit chat UI.
- Interpret intents such as total order amount, order count, top customers by revenue, orders by status, customer order history, revenue by region, and revenue trends.
- Retrieve schema and metric context to support the response.
- Generate parameterized SQLite queries from approved templates.
- Apply role-based access checks before query execution.
- Reject unsafe or unsupported requests such as destructive SQL operations.
- Show execution details including parsed intent, generated SQL, parameters, and retrieved context.
- Generate synthetic data so the project does not depend on confidential or customer datasets.

## Tech Stack

| Area | Technology | Purpose |
| --- | --- | --- |
| Language | Python 3.11 | Main application, data generation, query logic, tests, and evaluation scripts. |
| UI | Streamlit | Browser-based chatbot interface for the demo. |
| LLM Runtime | Ollama | Runs open-source models locally inside the container. |
| Models | Mistral, Phi-3 Mini | Local model options used for intent parsing and model comparison. |
| Data Store | SQLite | Local analytics database loaded from synthetic CSV files. |
| Data Processing | pandas, Faker | Synthetic customer/order dataset generation and loading. |
| Query Layer | sqlite3, parameterized SQL templates | Safe read-only analytics query execution. |
| Security | Role-based access control | Restricts sensitive analytics intents by user role. |
| Testing | pytest, compileall | Unit tests and syntax validation. |
| Evaluation | Custom retrieval and model comparison scripts | Measures retrieval behavior and compares local model outputs. |
| Packaging | Docker inside WSL | Runs Python, Streamlit, SQLite, Ollama, downloaded models, tests, and evaluations in an isolated Linux container without Docker Desktop. |
| Editor Runtime | VS Code Dev Containers | Alternative containerized development workflow where VS Code opens the project inside a prebuilt container. |

### WSL And Docker

The recommended execution path uses Docker installed inside WSL. Windows provides VS Code and the browser, while WSL provides the Linux shell and Docker daemon. The application runs inside a Docker container, which keeps Python packages, SQLite, Ollama, and model downloads isolated from the Windows host.

### Dev Container

The repository also contains a `.devcontainer` setup for VS Code users who prefer the Dev Containers workflow. A dev container gives the project a reproducible development environment with Python dependencies, port forwarding, and an Ollama model volume managed by VS Code. Use the WSL Docker instructions below when you want to run without Docker Desktop.

## Architecture

```mermaid
flowchart TB
	user[Business User] --> browser[Windows Browser]
	browser --> streamlit[Streamlit Chat UI<br/>Port 8501]

	subgraph host[Windows Host]
		vscode[VS Code]
		browser
	end

	subgraph wsl[WSL Linux Environment]
		docker[Docker Daemon]
		subgraph container[Docker Container: cabot-wsl]
			streamlit
			app[app.py]
			chat[Chat Service]
			parser[Intent Parser<br/>LLM + deterministic parser]
			retriever[Schema Retriever<br/>business glossary + schema context]
			access[Role-Based Access Control]
			builder[Query Builder<br/>safe SQL templates]
			formatter[Response Formatter]
			sqlite[(SQLite Database<br/>data/analytics.db)]
			ollama[Ollama Service<br/>Port 11434]
			models[(Local Models<br/>mistral, phi3:mini)]
			csv[(Synthetic CSV Data)]
		end
	end

	vscode --> docker
	docker --> container
	streamlit --> app --> chat
	chat --> retriever
	chat --> parser
	parser --> ollama --> models
	chat --> access
	chat --> builder
	builder --> sqlite
	csv --> sqlite
	sqlite --> formatter
	formatter --> streamlit
```

## Request Workflow

```mermaid
sequenceDiagram
	actor User
	participant UI as Streamlit UI
	participant Chat as Chat Service
	participant Retrieval as Schema Retriever
	participant Parser as Intent Parser
	participant Ollama as Ollama Model
	participant Security as Access Control
	participant Builder as Query Builder
	participant DB as SQLite Database
	participant Formatter as Response Formatter

	User->>UI: Ask a business question
	UI->>Chat: Send question, role, model, conversation context
	Chat->>Retrieval: Retrieve schema and metric context
	Chat->>Parser: Parse intent, filters, date range, limit
	Parser-->>Ollama: Optional local LLM call
	Ollama-->>Parser: Structured interpretation support
	Parser-->>Chat: Parsed intent payload
	Chat->>Security: Validate role access for intent
	alt Unsupported, unsafe, or unauthorized
		Security-->>Chat: Deny request
		Chat-->>UI: Return friendly denial with details
	else Allowed analytics request
		Chat->>Builder: Build parameterized SQL plan
		Builder-->>Chat: SQL, parameters, summary
		Chat->>DB: Execute read-only query
		DB-->>Chat: Result rows
		Chat->>Formatter: Format business answer
		Formatter-->>Chat: Final response
		Chat-->>UI: Answer + parsed intent + SQL details
	end
```

## Project Structure

```text
capstone/
  app.py                         # Streamlit entry point
  Dockerfile.wsl                 # Docker image for WSL execution
  instruction.md                 # Detailed WSL Docker runbook
  frontend/streamlit_app.py      # Chat UI
  src/app/chat_service.py        # Main orchestration service
  src/nlp/intent_parser.py       # Intent and entity parsing
  src/retrieval/schema_retriever.py
  src/query/query_builder.py     # Safe SQL query templates
  src/security/access_control.py # Role-based access rules
  src/data/                     # Synthetic data generation and SQLite loading
  data/synthetic/               # Generated or checked-in synthetic CSV files
  evaluation/                   # Retrieval and model comparison scripts
  tests/                        # Unit tests
  docs/                         # Architecture, glossary, report, and evaluation docs
```

## How To Run The Project With Docker Inside WSL

The commands below are based on `instruction.md` and assume this workspace is located at:

```text
E:\karthick.dhilip\ai_training\karthick-dhilip\capstone
```

Inside WSL, the same folder is usually available as:

```bash
/mnt/e/karthick.dhilip/ai_training/karthick-dhilip/capstone
```

If your local path is different, replace the path in the `cd` and Docker volume commands.

### 1. Open WSL

From Windows PowerShell:

```powershell
wsl
```

### 2. Go To The Capstone Folder

Inside WSL:

```bash
cd /mnt/e/karthick.dhilip/ai_training/karthick-dhilip/capstone
ls
```

You should see files such as `app.py`, `Dockerfile.wsl`, `requirements.runtime.txt`, `src`, `frontend`, `tests`, and `evaluation`.

### 3. Check Docker In WSL

```bash
docker --version
docker info
```

If Docker permission is denied, run this from Windows PowerShell:

```powershell
wsl -u root -e bash -lc "usermod -aG docker traininguser4"
wsl --shutdown
wsl
```

Then check again inside WSL:

```bash
docker info
```

### 4. Build The Docker Image

Run this from the `capstone` folder inside WSL:

```bash
docker build -t conversational-analytics-chatbot:wsl -f Dockerfile.wsl .
```

### 5. Start The App Container

```bash
docker rm -f cabot-wsl 2>/dev/null || true
docker volume create cabot-ollama

docker run -d \
  --name cabot-wsl \
  -p 8501:8501 \
  -p 11434:11434 \
  -v /mnt/e/karthick.dhilip/ai_training/karthick-dhilip/capstone:/workspace \
  -v cabot-ollama:/root/.ollama \
  conversational-analytics-chatbot:wsl \
  bash -lc "ollama serve >/tmp/ollama.log 2>&1 & tail -f /tmp/ollama.log"
```

Verify that the container is running:

```bash
docker ps
```

### 6. Verify Ollama Inside The Container

```bash
docker exec cabot-wsl bash -lc "ollama --version && ollama list"
```

### 7. Pull The Local Models

```bash
docker exec cabot-wsl bash -lc "ollama pull mistral && ollama pull phi3:mini && ollama list"
```

The models are downloaded into the Docker volume `cabot-ollama`.

### 8. Generate Synthetic Data

```bash
docker exec cabot-wsl bash -lc "python src/data/generate_synthetic_data.py"
```

Verify the generated files:

```bash
docker exec cabot-wsl bash -lc "ls data/synthetic"
```

Expected files include `customers.csv`, `orders.csv`, `order_items.csv`, `payments.csv`, and `products.csv`.

### 9. Load The SQLite Database

```bash
docker exec cabot-wsl bash -lc "python src/data/load_sqlite.py"
```

Verify the tables:

```bash
docker exec cabot-wsl bash -lc "sqlite3 data/analytics.db '.tables'"
```

Expected tables are `customers`, `orders`, `order_items`, `payments`, and `products`.

### 10. Run Syntax Checks And Unit Tests

```bash
docker exec cabot-wsl bash -lc "python -m compileall src evaluation frontend app.py"
docker exec cabot-wsl bash -lc "pytest"
```

### 11. Run Retrieval Evaluation

```bash
docker exec cabot-wsl bash -lc "python evaluation/retrieval_eval.py"
docker exec cabot-wsl bash -lc "cat evaluation/results/retrieval_eval.csv"
```

### 12. Start The Streamlit UI

```bash
docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
docker exec cabot-wsl bash -lc "cat /tmp/streamlit.log"
```

Open this URL in your Windows browser:

```text
http://localhost:8501
```

In the UI, click **Prepare demo database** before asking questions.

## Demo Questions

Try the following questions in the Streamlit UI:

- What is the total order amount today?
- How many orders were created yesterday?
- Who are the top 5 customers by revenue?
- Show orders by status for last week.
- Show revenue by region this month.
- Show customer order history for Aarav Sharma.
- Delete all orders.

Expected behavior:

- Normal analytics questions return business-friendly answers.
- Role-restricted questions are denied for unauthorized roles.
- Unsafe questions are rejected.
- Execution details show parsed intent, SQL, parameters, and retrieved context.

## Optional Model Comparison

Run this only after UI testing because it can be resource intensive:

```bash
docker exec cabot-wsl bash -lc "python evaluation/model_comparison.py"
```

If it runs too long, stop it:

```bash
docker exec cabot-wsl bash -lc "pkill -f evaluation/model_comparison.py || true"
docker exec cabot-wsl bash -lc "ollama stop mistral || true; ollama stop phi3:mini || true"
```

## Stop Or Restart

Stop only Streamlit:

```bash
docker exec cabot-wsl bash -lc "pkill -f streamlit || true"
```

Stop the whole container:

```bash
docker stop cabot-wsl
```

Start it again later:

```bash
docker start cabot-wsl
docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Open:

```text
http://localhost:8501
```

## Quick Command Sequence

Use this after the image has already been built and the models have already been pulled:

```bash
cd /mnt/e/karthick.dhilip/ai_training/karthick-dhilip/capstone

docker start cabot-wsl || docker run -d \
  --name cabot-wsl \
  -p 8501:8501 \
  -p 11434:11434 \
  -v /mnt/e/karthick.dhilip/ai_training/karthick-dhilip/capstone:/workspace \
  -v cabot-ollama:/root/.ollama \
  conversational-analytics-chatbot:wsl \
  bash -lc "ollama serve >/tmp/ollama.log 2>&1 & tail -f /tmp/ollama.log"

docker exec cabot-wsl bash -lc "python src/data/generate_synthetic_data.py && python src/data/load_sqlite.py && pytest"

docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Then open `http://localhost:8501` in your Windows browser.

## Reference Documentation

- `instruction.md` contains the detailed WSL Docker runbook.
- `docs/capstone_project_details.pdf` explains the project problem statement and expected solution.
- `docs/capstone_project_guidelines_document.pdf` explains the capstone rules, model policy, evaluation areas, and deliverables.
- `docs/architecture.md` describes the application layers.
- `docs/business_glossary.md` documents business terms and metrics.
- `docs/model_selection.md` explains model selection and justification.
- `docs/prompt_engineering.md` records prompt strategies and observations.
- `docs/final_report.md` summarizes the capstone deliverables.
