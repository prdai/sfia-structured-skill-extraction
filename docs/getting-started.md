# Getting started

Setup and reproduction steps for the matchers, the evaluation and the corpus pipeline. For what the project is and what it found, see the [README](../README.md).

There are two paths:

- [Reproduce the results](#reproduce-the-results) with the checked-in data.
- [Rebuild the corpus](#rebuild-the-corpus) from a fresh SFIA crawl.

## Repository layout

| Path | Contents |
|---|---|
| [`data/`](../data) | Crawled SFIA pages, the SFIA 9 summary chart and the skill-level corpus. Mirrored on [Hugging Face](https://huggingface.co/datasets/Programmer-RD-AI/sfia-structured-skill-extraction). |
| [`crawler/`](../crawler/README.md) | Cloudflare Worker that crawls sfia-online.org and stores the raw dataset in R2 |
| [`structured-extraction/`](../structured-extraction/README.md) | Extracts and verifies the skill-level corpus from the raw crawl |
| [`keyword-matcher/`](../keyword-matcher/README.md) | BM25 lexical baseline |
| [`embedding-matcher/`](../embedding-matcher/README.md) | Qdrant retrieval with pointwise LLM reranking |
| [`llm-matcher/`](../llm-matcher/README.md) | Workers AI LLM matching with constrained JSON output and no retrieval |
| [`agentic-rag-matcher/`](../agentic-rag-matcher/README.md) | Single-agent RAG over dense and BM25 retrieval |
| [`multi-agent-rag-matcher/`](../multi-agent-rag-matcher/README.md) | Retriever, matcher and verifier crew |
| [`evals/`](../evals/README.md) | Benchmark roles, shared scoring harness and results |
| [`explorer/`](../explorer/README.md) | Astro and Cloudflare Worker demo behind [sfia.prdai.dev](https://sfia.prdai.dev) |
| [`paper/`](../paper) | LaTeX source and compiled paper |
| [`talk/`](../talk/README.md) | ICAC 2026 slides and figures |

The matchers, `structured-extraction/` and `evals/` are uv-managed Python projects. `crawler/` and `explorer/` are TypeScript projects.

## Prerequisites

- Python 3.12 or 3.13. The two RAG matchers do not support 3.14.
- [uv](https://docs.astral.sh/uv/)
- Docker, for the local Qdrant used by `embedding-matcher/` and both RAG matchers
- Cloudflare credentials in each component's `.env` file for LLM and embedding calls: `CF_ACCOUNT_ID`, `CF_API_EMAIL`, `CF_API_KEY` and, optionally, `CF_GATEWAY_ID`

## Reproduce the results

### Run single queries

From the repository root:

```bash
make vector-db
make ingest
make search TEXT="builds and tests python services"
make llm-match TEXT="leads solution architecture for complex enterprise systems"
```

`make help` lists every target.

### Run the evaluation

With Qdrant running and ingested:

```bash
cd evals
uv venv && uv pip install -e .
uv run eval-keyword
uv run eval-embedding
uv run eval-llm
uv run eval-agentic-rag
uv run eval-multi-agent-rag
uv run eval-compare
```

Results are written to `evals/results.json`. Model and configuration sweeps are logged to `evals/experiments.json`.

## Rebuild the corpus

Only needed to regenerate the SFIA corpus itself.

1. Crawl the SFIA pages with [`crawler/`](../crawler/README.md) to produce the raw dataset JSON.
2. Extract skill-level records with [`structured-extraction/`](../structured-extraction/README.md).
3. Copy the output over the shared corpus:

   ```bash
   cp structured-extraction/output/skill-level-records.json data/sfia-skill-level-records.json
   ```

4. Run `make ingest` again, then rerun the evaluation.
