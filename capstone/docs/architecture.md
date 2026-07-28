# Architecture

## User Interface Layer

The user interacts with a Streamlit chat application running inside the VS Code devcontainer. VS Code forwards port 8501 to the host browser for demo access.

## NLP And Processing Layer

The NLP layer uses an Ollama-hosted open-source model inside the devcontainer to classify intent and extract entities. A deterministic heuristic parser is also included for reliability and automated testing.

## Application Logic Layer

The chat service orchestrates retrieval, intent parsing, role-based access checks, safe SQL template generation, SQLite execution, and response formatting.

## Data Layer

The application uses synthetic customer and order data loaded into a SQLite database at `data/analytics.db`. The database runs inside the devcontainer workspace and contains customers, products, orders, order items, and payments.

## Infrastructure Layer

The host machine provides Docker Desktop, VS Code, and the Dev Containers extension only. The backend, frontend, database, Ollama service, model files, tests, and evaluation scripts run inside the devcontainer.

## Workflow

1. User asks a natural-language analytics question.
2. RAG retrieves schema and metric context from the glossary and built-in schema notes.
3. The intent parser extracts intent, metric, date range, filters, grouping, and limit.
4. Access control validates the request for the selected role.
5. The query builder creates safe parameterized SQL from approved templates.
6. SQLite executes the read-only query.
7. The response formatter returns a business-friendly answer.
8. Streamlit displays the answer and execution details.
