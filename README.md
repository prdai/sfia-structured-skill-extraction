# SFIA structured skill extraction

Research code, data and evaluation for mapping free text, such as a job or course description, to professional skills and the level of responsibility each one is practised at.

**Accepted at IEEE ICAC 2026 and winner of the Overall Industry Best Paper Award.**

[![Paper on arXiv](https://img.shields.io/badge/Paper-arXiv%3A2609.35806-B31B1B?logo=arxiv&logoColor=white)](https://arxiv.org/abs/2609.35806)
[![ICAC 2026 slides](https://img.shields.io/badge/Slides-ICAC%202026-946C2A)](talk/deck/ICAC2026_564.pdf)
[![Live demo](https://img.shields.io/badge/Demo-sfia.prdai.dev-2464B4)](https://sfia.prdai.dev)
[![Dataset on Hugging Face](https://img.shields.io/badge/Dataset-Hugging%20Face-FFD21E?logo=huggingface&logoColor=white)](https://huggingface.co/datasets/Programmer-RD-AI/sfia-structured-skill-extraction)
[![Getting started guide](https://img.shields.io/badge/Docs-Getting%20started-162D50)](docs/getting-started.md)

![System architecture. Corpus pipeline: a crawler stores SFIA 9 pages, LLM agents extract records, and a range guard and verifier check them into a corpus of 669 records. Matching strategies: five matchers take a role summary and query a BM25 index, a Qdrant vector store, both or neither. Evaluation: a harness scores the predicted skill and level pairs against 30 expert-mapped ICT roles.](docs/assets/overview.png)

## The problem

Most skill extraction tools produce flat labels. "Cloud architecture" says nothing about whether a person follows instructions, works independently or sets strategy, and that difference matters when hiring or planning a team.

The [Skills Framework for the Information Age](https://sfia-online.org/en/sfia-9) (SFIA) records it. SFIA 9 defines 147 professional skills across seven levels of responsibility. This project asks how accurately free text can be mapped to SFIA skills, which approaches get the level right, and whether AI agents do better than simpler methods.

## The approach

The work has three parts:

1. **Build the corpus.** An automated pipeline crawls the public SFIA 9 documentation, extracts the description of each skill at each level, and checks every record against its source. The result is an open corpus of 669 records covering all 147 skills.
2. **Match free text.** Five strategies turn a description into skill and level pairs: a keyword baseline, vector retrieval with reranking, a language model with no retrieval, a single agent that searches the corpus, and a crew of three agents.
3. **Score the matchers.** Every strategy runs on the same 30 European ICT role profiles, each mapped to SFIA by experts.

## What the research found

- **Finding skills and judging levels are different problems.** Vector retrieval had the highest skill score (F1 0.232) and the worst level accuracy, matching the expert level 18% of the time.
- **Levels need an explicit decision.** The single agent matched the expert level most often, at 53%. Strategies that choose a level directly had lower level error than picking the most similar text.
- **More agents did not help.** The three-agent crew took about twice as long as the single agent, with no gain in skill F1 and worse level accuracy.

The task remains hard, and these results are a baseline. The benchmark has 30 short role summaries, each strategy was scored in a single run, and the skill F1 gap between vector retrieval and the agents is within run-to-run variation. The role profiles also predate SFIA 9, which caps recall at 0.69 for every strategy. The [paper](https://arxiv.org/abs/2609.35806) covers the full results and limitations.

## Paper and talk

"From Lexical Baselines to Agentic Retrieval-Augmented Generation: Structured Skill and Responsibility-Level Extraction with the SFIA Framework", by Ranuga Disansa, U. S. Samarasinghe and Lasith Gunawardena.

Presented at the 8th IEEE International Conference on Advancements in Computing (ICAC 2026), where it received the Overall Industry Best Paper Award.

- Paper: [arXiv](https://arxiv.org/abs/2609.35806) or [conference PDF](paper/main.pdf)
- Slides: [PDF](talk/deck/ICAC2026_564.pdf), [PowerPoint](talk/deck/ICAC2026_564.pptx) or [Google Slides](https://docs.google.com/presentation/d/1fzuI0UVKw96mOoGm0wMpKHZ4F9lHo6ci/edit?usp=sharing)

## Explore further

- **Try it:** paste a role description into the [live explorer](https://sfia.prdai.dev), or browse the SFIA 9 skill catalogue.
- **Run it:** [Getting started](docs/getting-started.md) covers setup, the repository layout, reproducing the evaluation and rebuilding the corpus.
- **Cite it:** citation metadata is in [`CITATION.cff`](CITATION.cff).

Licensed under [Apache 2.0](LICENSE).
