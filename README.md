# Conversational Analytics Chatbot

This repository contains the capstone proof of concept for the AI Training for Engineers program: a conversational analytics chatbot for customer, order, product, payment, and revenue data.

The project addresses self-service analytics by allowing users to ask natural-language questions such as revenue by region, top customers, order count, and order status. The application converts those questions into controlled read-only analytics queries over a local SQLite database built from synthetic data.

The capstone uses open-source/local tooling only, including Ollama-hosted models, Streamlit for the chat UI, SQLite for analytics storage, and Docker inside WSL for repeatable execution.

## What This Project Covers

- Natural-language analytics over synthetic customer and order data.
- Local LLM usage with Ollama and open-source models such as Mistral and Phi-3 Mini.
- Intent parsing, schema retrieval, role-based access control, safe SQL query building, and response formatting.
- Streamlit demo UI with execution details for parsed intent, SQL, parameters, and retrieved context.
- Unit tests, retrieval evaluation, model comparison, and capstone documentation.

See `capstone/README.md` for architecture diagrams, tech stack details, and complete WSL Docker execution steps.

## Suggested Reading Order

1. Start with `capstone/README.md` for the main project overview and run instructions.
2. Review `capstone/docs/architecture.md` and `capstone/docs/business_glossary.md` to understand the application layers and business terms.
3. Review `capstone/docs/model_selection.md`, `capstone/docs/prompt_engineering.md`, and `capstone/docs/final_report.md` for capstone deliverables.

## Notes

- The capstone uses synthetic/generated data and does not require confidential or customer datasets.
- The recommended capstone execution path is Docker inside WSL; detailed commands are maintained in `capstone/instruction.md` and summarized in `capstone/README.md`.
- The detailed problem statement and capstone guideline documents are available under `capstone/docs/`.