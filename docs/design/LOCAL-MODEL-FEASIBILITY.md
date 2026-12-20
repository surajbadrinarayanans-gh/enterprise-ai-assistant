# Local-first LLM: feasibility on our hardware (and what "40-50%" can honestly mean)

| | |
|---|---|
| Status | Draft v0.1, 2026-12-20 |
| Question | Can a local model on a MacBook replace a large share of Claude/ChatGPT usage, saving tokens and cloud compute? |
| Short answer | **Yes for a share of the *requests*, no for matching the *capability*.** Plan on routing, not replacing. Validate with our own benchmarks (section 6) before promising any number. |

## 1. The hardware (measured on this machine)
| Item | Value | What it means |
|---|---|---|
| Chip | Apple **M3 Pro**, 11 CPU cores (5 + 6), **14-core GPU**, Metal 4 | We are **not CPU-only**: llama.cpp, Ollama and MLX use the GPU through Metal |
| Memory | **18 GB unified** (CPU and GPU share it) | The hard limit for everything |
| Usable for a model | roughly **12-13 GB** | macOS, Docker, the IDE and Postgres need the rest |
| Disk | 460 GB (325 GB free) | plenty for model files |

The partner's machine and the company laptop will differ. **Record each machine's specs in this file** and benchmark on each.

## 2. What fits
| Model size (4-bit) | Weights | Fits? | Realistic use |
|---|---|---|---|
| 3-4B | ~2-3 GB | easily, with room for Postgres and Docker | triage, classification, extraction, routing |
| 7-8B | ~4.5-5 GB | yes, with a long context | RAG answers, summaries, drafting |
| 14B | ~9 GB | tight while Docker + Postgres run | better reasoning; likely used alone |
| 30B+ | 18 GB+ | **no** | cloud only |

Speed: public numbers for 7-8B models on an M3 Pro vary widely (estimates from about 15 to 60 tokens/second), and none were measured on our exact setup. **Do not rely on them; benchmark** (section 6).

## 3. The real bottleneck: context memory (the KV cache)
Weights are fixed; the **KV cache grows with every token** of context. For a Llama-3.1-8B-style model (32 layers, 8 KV heads, head dim 128):

`32 × 8 × 128 × 2 (K and V) × 2 bytes (fp16) = 131,072 bytes ≈ 128 KB per token`

| Context length | KV cache (fp16) | with 8-bit KV | with 4-bit KV |
|---|---|---|---|
| 8K tokens | ~1 GB | ~0.5 GB | ~0.25 GB |
| 32K tokens | ~4 GB | ~2 GB | ~1 GB |
| 128K tokens | ~16 GB | ~8 GB | ~4 GB |

So a long context on 18 GB is possible only with tricks, and **prompt processing (prefill) is slow** on a laptop: reading 20K tokens can take tens of seconds to minutes. That is why "just stuff everything into context" does not work locally, and why the optimizations below matter.

## 4. Optimization techniques (this is the real engineering value)
| Technique | Effect | Cost / caveat |
|---|---|---|
| **Retrieve, don't stuff** (RAG with a tight top-k) | Keeps prompts at 2-4K tokens instead of 30K | needs good chunking and retrieval (our core product) |
| **Prefix (prompt) caching** | Reuses the KV cache of the unchanged system prompt + tool definitions; large drop in time-to-first-token | cache-friendly prompt layout: static parts first |
| **KV-cache quantization** (8-bit, 4-bit) | 2-4x less KV memory, so longer context | small quality loss at 4-bit; measure |
| **Semantic cache** (embed the question, reuse near-identical answers) | Zero LLM cost on repeats | stale answers: needs TTL + doc-version keys |
| **Conversation memory compression** (rolling summary + facts store instead of full history) | Constant-size memory | summaries can drop details; evaluate |
| **Cascade routing** (small model first, escalate when unsure) | Most traffic stays local | needs a confidence signal and evals |
| **Structured output + short answers** | Fewer generated tokens | prompt design |
| **Speculative decoding** (draft model proposes, big model verifies) | Faster generation | extra memory for the draft model |
| **Right-size by task** (3-4B for triage, 8B for answers) | Faster and cheaper | more models to manage |

## 5. What "40-50% of Claude/ChatGPT" can honestly mean
- **Not:** a local 8B model matching a frontier model's reasoning, coding or long-document skills. It will not.
- **Yes, plausibly:** **40-50% of our system's requests** handled locally without calling a paid model, because many requests are easy: classify an event, extract fields, answer from one retrieved chunk, deduplicate, summarise a short thread, check "is this doc stale?".
- **We make it measurable:** the gateway logs, per request, *which model answered*, tokens, latency, cost and quality score from the eval harness. The headline metric is **"% of requests served locally at ≥ X% of the cloud model's quality score"**, plus **cloud tokens avoided per day**. If we hit 40-50% on our own workload with a stated quality bar, that is a real, defensible result. If we hit 25%, that is still a real result, reported honestly.

## 6. How we validate (slice S9, and a spike earlier)
1. Pick 2-3 candidate models (for example a 3-4B and a 7-8B) in llama.cpp (Metal) and MLX.
2. Benchmark on each machine: prompt-processing and generation tokens/second at 2K, 8K, 16K context; peak memory; time-to-first-token with and without prefix caching; KV 16-bit vs 8-bit vs 4-bit.
3. Build the golden set (S4) with easy / medium / hard questions and agent triage cases. Score local vs cloud answers.
4. Choose the routing threshold from the data. Publish the results in `docs/design/` as an ADR.

## 7. Production on AWS
A Graviton CPU instance can serve a small quantized model for light traffic; GPU instances are expensive and only worth it for demos or measured need. The cloud model API stays as the fallback tier. Decide in an ADR after the benchmarks.

## 8. Risks
Quality gap on hard tasks · thermal throttling and battery on laptops · model licences · memory pressure when Docker, Postgres and the model run together (benchmark with the whole stack running) · benchmark numbers from the web are not our numbers.
