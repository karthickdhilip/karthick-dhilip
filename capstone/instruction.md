# WSL Docker Execution Instructions

Use this guide to run and test the Conversational Analytics Chatbot from your machine using Docker installed inside WSL.

This flow does not require Docker Desktop. The application runs in Docker inside WSL.

## What Runs Where

Windows host:

- VS Code
- Browser
- WSL launcher

WSL:

- Docker daemon
- Docker CLI

Docker container:

- Python backend
- Streamlit frontend
- SQLite database
- Ollama service
- Downloaded models
- Test and evaluation commands

## 1. Open WSL

Open Windows PowerShell and run:

```powershell
wsl
```

You should now be inside a Linux shell.

## 2. Go To Project Folder

Inside WSL, run:

```bash
cd /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan
```

Verify files exist:

```bash
ls
```

You should see files such as:

```text
app.py
Dockerfile.wsl
requirements.runtime.txt
src
frontend
tests
evaluation
```

## 3. Check Docker In WSL

Run:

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

## 4. Build The Docker Image

Inside WSL, from the project folder:

```bash
docker build -t conversational-analytics-chatbot:wsl -f Dockerfile.wsl .
```

Expected result:

```text
naming to docker.io/library/conversational-analytics-chatbot:wsl
```

## 5. Start The App Container

Run:

```bash
docker rm -f cabot-wsl 2>/dev/null || true

docker volume create cabot-ollama

docker run -d \
  --name cabot-wsl \
  -p 8501:8501 \
  -p 11434:11434 \
  -v /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan:/workspace \
  -v cabot-ollama:/root/.ollama \
  conversational-analytics-chatbot:wsl \
  bash -lc "ollama serve >/tmp/ollama.log 2>&1 & tail -f /tmp/ollama.log"
```

Verify the container is running:

```bash
docker ps
```

You should see:

```text
cabot-wsl
```

## 6. Verify Ollama Inside Container

Run:

```bash
docker exec cabot-wsl bash -lc "ollama --version && ollama list"
```

Expected:

```text
ollama version ...
```

## 7. Pull Models Inside Container

Run:

```bash
docker exec cabot-wsl bash -lc "ollama pull mistral && ollama pull phi3:mini && ollama list"
```

Expected models:

```text
mistral
phi3:mini
```

Important: this downloads models into the Docker volume `cabot-ollama`, not directly into Windows.

## 8. Generate Synthetic Data

Run:

```bash
docker exec cabot-wsl bash -lc "python src/data/generate_synthetic_data.py"
```

Expected:

```text
Generated synthetic data in data/synthetic
```

Verify:

```bash
docker exec cabot-wsl bash -lc "ls data/synthetic"
```

Expected files:

```text
customers.csv
orders.csv
order_items.csv
payments.csv
products.csv
```

## 9. Load SQLite Database

Run:

```bash
docker exec cabot-wsl bash -lc "python src/data/load_sqlite.py"
```

Expected:

```text
Loaded SQLite database at data/analytics.db
```

Verify tables:

```bash
docker exec cabot-wsl bash -lc "sqlite3 data/analytics.db '.tables'"
```

Expected tables:

```text
customers
orders
order_items
payments
products
```

## 10. Run Syntax Check

Run:

```bash
docker exec cabot-wsl bash -lc "python -m compileall src evaluation frontend app.py"
```

Expected: no errors.

## 11. Run Unit Tests

Run:

```bash
docker exec cabot-wsl bash -lc "pytest"
```

Expected:

```text
9 passed
```

## 12. Run Retrieval Evaluation

Run:

```bash
docker exec cabot-wsl bash -lc "python evaluation/retrieval_eval.py"
```

Expected:

```text
Wrote retrieval evaluation results to evaluation/results/retrieval_eval.csv
```

View results:

```bash
docker exec cabot-wsl bash -lc "cat evaluation/results/retrieval_eval.csv"
```

## 13. Start The Frontend UI

Run:

```bash
docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Check Streamlit log:

```bash
docker exec cabot-wsl bash -lc "cat /tmp/streamlit.log"
```

Expected:

```text
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

Open this in your Windows browser:

```text
http://localhost:8501
```

## 14. Test UI Questions

In the Streamlit UI, click:

```text
Prepare demo database
```

Then ask these questions:

```text
What is the total order amount today?
```

```text
How many orders were created yesterday?
```

```text
Who are the top 5 customers by revenue?
```

```text
Show orders by status for last week.
```

```text
Show revenue by region this month.
```

```text
Show customer order history for Aarav Sharma.
```

```text
Delete all orders.
```

Expected behavior:

- Normal analytics questions return business answers.
- Role-restricted questions are denied for unauthorized roles.
- Unsafe questions are rejected.
- The Execution details section shows parsed intent, SQL, parameters, and retrieved context.

## 15. Optional Model Comparison

Do not run this while using the UI because it can make WSL slow:

```bash
docker exec cabot-wsl bash -lc "python evaluation/model_comparison.py"
```

Run it only after UI testing is complete.

If it runs too long, stop it:

```bash
docker exec cabot-wsl bash -lc "pkill -f evaluation/model_comparison.py || true"
```

Stop loaded Ollama models if needed:

```bash
docker exec cabot-wsl bash -lc "ollama stop mistral || true; ollama stop phi3:mini || true"
```

## 16. Stop The Application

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
```

Then restart the UI:

```bash
docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

## 17. Full Clean Restart

Use this if the container gets stuck:

```bash
docker rm -f cabot-wsl 2>/dev/null || true

docker run -d \
  --name cabot-wsl \
  -p 8501:8501 \
  -p 11434:11434 \
  -v /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan:/workspace \
  -v cabot-ollama:/root/.ollama \
  conversational-analytics-chatbot:wsl \
  bash -lc "ollama serve >/tmp/ollama.log 2>&1 & tail -f /tmp/ollama.log"
```

Then run:

```bash
docker exec cabot-wsl bash -lc "python src/data/generate_synthetic_data.py && python src/data/load_sqlite.py"

docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Open:

```text
http://localhost:8501
```

## 18. If WSL Becomes Unresponsive

From Windows PowerShell:

```powershell
wsl --shutdown
```

Then reopen WSL:

```powershell
wsl
```

Go back to the project:

```bash
cd /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan
```

Start the container:

```bash
docker start cabot-wsl
```

Restart UI:

```bash
docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Open:

```text
http://localhost:8501
```

## 19. Quick Command Sequence

Use this after the image has already been built and models have already been pulled:

```bash
cd /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan

docker start cabot-wsl || docker run -d \
  --name cabot-wsl \
  -p 8501:8501 \
  -p 11434:11434 \
  -v /mnt/e/karthick.dhilip/conversational-analytics-chatbot/plan:/workspace \
  -v cabot-ollama:/root/.ollama \
  conversational-analytics-chatbot:wsl \
  bash -lc "ollama serve >/tmp/ollama.log 2>&1 & tail -f /tmp/ollama.log"

docker exec cabot-wsl bash -lc "python src/data/generate_synthetic_data.py && python src/data/load_sqlite.py && pytest"

docker exec -d cabot-wsl bash -lc "streamlit run app.py --server.address 0.0.0.0 --server.port 8501 >/tmp/streamlit.log 2>&1"
```

Then open:

```text
http://localhost:8501
```
