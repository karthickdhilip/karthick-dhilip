# Final Report: Conversational Analytics Bot

## 1. Problem Statement

Business users often wait on IT teams for simple customer and order analytics. This creates delays, operational bottlenecks, and low adoption of self-service analytics. The project implements a conversational analytics bot that answers customer/order questions in natural language using a secure, containerized, open-source stack.

## 2. Dataset Source

The project uses synthetic data generated locally with deterministic scripts. No company internal data, confidential datasets, customer data, or proprietary documents are used.

Synthetic entities:

- Customers
- Products
- Orders
- Order items
- Payments

The database is loaded into SQLite at `data/analytics.db` inside the devcontainer.

## 3. Model Comparison

Models are run through Ollama inside the devcontainer. The baseline comparison includes:

- Mistral 7B Instruct
- Phi-3 Mini

Run:

```bash
python evaluation/model_comparison.py
```

Results are written to:

```text
evaluation/results/model_comparison.csv
```

## 4. Selection Justification

The selected model should be justified using accuracy, latency, compute cost, model size, and use-case fit. Mistral 7B is the provisional choice for best instruction quality. Phi-3 Mini is the fallback for constrained resources.

## 5. Demo Results

The Streamlit demo supports:

- total order amount
- order count
- top customers by revenue
- order status summaries
- revenue by region
- monthly revenue trend
- role-based access checks
- unsafe request rejection

Run:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## 6. Limitations And Future Work

Limitations:

- SQLite is used for demo simplicity rather than enterprise-scale workloads.
- Intent parsing supports a focused set of customer/order analytics intents.
- Local model performance depends on devcontainer CPU/RAM allocation.

Future work:

- Add PostgreSQL support.
- Add richer multi-turn context resolution.
- Add chart rendering for trends.
- Add more roles and column-level access controls.
- Add larger public retail datasets if licensing is clear.

## 7. Documentation Of Prompts Used

Prompt variants are documented in `docs/prompt_engineering.md`.

## RAG Design And Retrieval Quality

RAG is used for schema, glossary, metric definitions, and approved query examples. Retrieval evaluation measures Recall@1, Recall@3, and MRR.

Run:

```bash
python evaluation/retrieval_eval.py
```

Results are written to:

```text
evaluation/results/retrieval_eval.csv
```

## Testing And Reliability

Run:

```bash
pytest
ruff check .
black .
```

## Responsible AI And Data Governance

- Open-source/local models only.
- No proprietary or paid AI APIs.
- No internal, confidential, customer, or proprietary data.
- Read-only SQL templates only.
- Role-based access checks before query execution.
