# Model Selection

## Candidate Models

The project compares at least two open-source/open-weight models running through Ollama inside the devcontainer:

- Mistral 7B Instruct
- Phi-3 Mini

Optional comparator if resources allow:

- Qwen2.5 7B Instruct

## Evaluation Criteria

| Criteria | Weight | Description |
|---|---:|---|
| Accuracy | 30 | Intent/entity/final answer correctness |
| Latency | 20 | Average response time in seconds |
| Cost/Compute | 20 | RAM/CPU practicality inside devcontainer |
| Size | 10 | Model size and local storage footprint |
| Use-case fit | 20 | Suitability for analytics intent extraction |

## Initial Scoring Template

| Criteria | Weight | Mistral 7B | Phi-3 Mini | Notes |
|---|---:|---:|---:|---|
| Accuracy | 30 | TBD | TBD | Fill after `evaluation/model_comparison.py` |
| Latency | 20 | TBD | TBD | Fill after benchmark |
| Cost/Compute | 20 | TBD | TBD | Container resource usage |
| Size | 10 | TBD | TBD | Smaller is easier to run |
| Use-case fit | 20 | TBD | TBD | Business analytics suitability |

## Provisional Selection

Mistral 7B is the preferred final model if the devcontainer has enough CPU/RAM because it usually provides stronger instruction following. Phi-3 Mini is the fallback for constrained hardware because it is smaller and faster.
