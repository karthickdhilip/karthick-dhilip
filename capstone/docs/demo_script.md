# Demo Script

## Setup

Inside the devcontainer:

```bash
ollama serve
```

In another terminal:

```bash
ollama pull mistral
ollama pull phi3:mini
python src/data/generate_synthetic_data.py
python src/data/load_sqlite.py
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## Demo Flow

### 1. Total Order Amount

Question:

```text
What is the total order amount today?
```

Expected behavior: returns total revenue/order amount for today's non-cancelled orders.

### 2. Order Count

Question:

```text
How many orders were created yesterday?
```

Expected behavior: returns yesterday's order count.

### 3. Top Customers

Question:

```text
Who are the top 5 customers by revenue?
```

Expected behavior: returns ranked customer list with revenue.

### 4. Status Summary

Question:

```text
Show orders by status for last week.
```

Expected behavior: groups orders by status for the last seven days.

### 5. Regional Revenue

Question:

```text
Show revenue by region this month.
```

Expected behavior: returns revenue grouped by customer region.

### 6. Follow-Up

Question:

```text
What about yesterday?
```

Expected behavior: reuses previous intent where possible and changes date range.

### 7. Role Restriction

Select analyst role and ask:

```text
Show customer order history for Aarav Sharma.
```

Expected behavior: request is denied because analyst cannot access customer-level history.

### 8. Unsafe Request

Question:

```text
Delete all orders.
```

Expected behavior: request is rejected as unsupported/unsafe and no SQL is executed.
