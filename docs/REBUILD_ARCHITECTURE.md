# Finalytics v2 — Architecture & Rebuild Plan

> **Grounded Indian Equity Research Platform**
> A from-scratch redesign. Evidence-backed analysis, transparent scoring, zero unsupported financial claims.

**Context this design is optimized for** (your answers):
- **Hardware:** MacBook Pro (Apple Silicon). Local inference via Ollama/Metal; hosted Claude API as quality fallback.
- **Goal:** Resume / portfolio showcase for an AI/ML role — optimize for *demonstrable depth + clean architecture + a great demo*, not regulatory scale.
- **Data:** Manually curated corpus (~15–20 banks/companies) — high quality over broad coverage.

---

## 0. The brutal part first — what I am cutting, and why

You asked me to challenge weak ideas. Here is where I push back hardest. **A portfolio project lives or dies by depth, not breadth.** One exceptional capability beats ten half-built ones. So:

| In the brief | Verdict | Reasoning |
|---|---|---|
| **vLLM** | ❌ Cut | vLLM needs an NVIDIA GPU. On a Mac, the path is Ollama / llama.cpp (Metal). Naming vLLM in a Mac project signals you didn't think about the hardware. Keep it as a *"if I later deploy to a GPU server"* footnote only. |
| **Price forecasting (LSTM / TFT / Transformer)** | ❌ Cut hard | This is the **single biggest credibility risk** in a finance-ML portfolio. Stock-price prediction projects scream "lookahead bias + overfitting" to any quant-literate reviewer. Predicting prices well enough to matter is a hedge-fund-grade problem; a demo that claims to do it reads as naive. **Replace with what's defensible:** factor scoring + honest backtesting (rank-IC), and *optionally* GARCH **volatility** forecasting (statistically legitimate, unlike price). |
| **8 specialized agents** | ⚠️ Collapse to 3 | Eight agents that all call the same retriever is *agent theater*. It adds latency and failure modes without adding intelligence. A supervisor + 3 genuinely distinct tools (Retrieval/RAG, Quant-scoring, Market-data) is the honest, defensible design — and still demonstrates LangGraph orchestration. |
| **ETFs + Mutual Funds + every index** | ⚠️ Defer | Curated corpus + portfolio scope = focus on **listed equities, banks first**. Indices/ETFs become "future scope." Breadth here is shallow; depth on banks is impressive. |
| **NSE/BSE live scraping** | ❌ Cut for MVP | They actively block scraping; this becomes a maintenance sinkhole. Curated PDFs + `yfinance`/`nsepython` for prices + RSS for news covers the demo. |
| **"Investment recommendations"** | ⚠️ Reframe | Reframe as *"evidence-backed analysis + transparent scores, with disclaimers."* This is both safer (SEBI Research-Analyst rules govern recommendations to the public) and more credible. A tool that says *"here's the evidence and the score logic, you decide"* is more impressive than one that says "BUY." |

**What survives and gets excellent:** a state-of-the-art **grounded RAG** with hybrid retrieval + reranking + enforced citations; a **transparent six-factor scoring engine** with backtesting; a **small, real multi-agent orchestration** in LangGraph; a **clean Bloomberg/Linear-grade UI**; and a **real evaluation harness**. That is a portfolio that survives a senior interviewer's questions.

---

## 1. System architecture

```mermaid
flowchart TB
    subgraph UI["Frontend — Next.js + shadcn/ui"]
        Q[Research / Q&A]
        C[Company page + score breakdown]
        CMP[Compare]
        PORT[Portfolio]
    end

    subgraph API["FastAPI — async, streaming"]
        GW[API Gateway / Router]
        STREAM[SSE token streaming]
    end

    subgraph ORCH["Orchestration — LangGraph supervisor"]
        SUP[Supervisor / Router]
        RAGA[RAG Agent]
        QUANT[Quant Agent]
        MKT[Market Agent]
        REP[Report Composer]
    end

    subgraph RAGPIPE["RAG Pipeline"]
        QR[Query rewrite / decompose]
        HYB[Hybrid retrieve: dense + BM25]
        FILT[Metadata filter]
        RR[Cross-encoder rerank]
        COMP[Context compression]
        GEN[Grounded generation + citations]
        FAITH[Faithfulness check]
    end

    subgraph STORE["Storage"]
        VDB[(Qdrant — vectors + payload)]
        RDB[(SQLite — fundamentals, scores, metadata)]
        BLOB[(data/ — source PDFs + backup)]
    end

    subgraph MODELS["Models — local-first"]
        EMB[bge-base embeddings — MPS]
        RANK[bge-reranker-v2-m3]
        LLM[Ollama: Qwen2.5-14B / Llama3.1-8B]
        CLOUD[Fallback: Claude API]
    end

    UI --> GW --> SUP
    SUP --> RAGA --> RAGPIPE
    SUP --> QUANT --> RDB
    SUP --> MKT
    RAGPIPE --> VDB
    RAGPIPE --> EMB & RANK & LLM
    LLM -. fallback .-> CLOUD
    REP --> STREAM --> UI
    SUP --> REP
```

**Design principles**
1. **Grounding is a hard invariant, not a feature.** No claim reaches the user without a `chunk_id` behind it. Enforced by structured output + a post-hoc faithfulness gate (§4).
2. **Local-first, cloud-optional.** Everything runs on the Mac. A single env flag swaps the generator to Claude for higher-quality demos. This *is* the resume story: "I built it to run fully local, with a hosted fallback."
3. **Deterministic where possible.** Scores are computed in Python from numbers, not asked of an LLM. The LLM *explains* scores; it never *invents* them.
4. **Boring storage.** SQLite + Qdrant + a folder of PDFs. No Kafka, no Spark, no microservices. A reviewer respects right-sized infra.

---

## 2. Folder structure

```text
finalytics/
├── README.md
├── docker-compose.yml          # Qdrant + API + frontend (Ollama runs native on Mac)
├── pyproject.toml              # uv / poetry — pinned deps
├── .env.example
│
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI app, lifespan, CORS (locked-down)
│   │   ├── config.py           # pydantic-settings; LOCAL vs CLOUD switch
│   │   ├── deps.py             # DI: stores, models, agents
│   │   └── routers/
│   │       ├── research.py     # /research  (RAG Q&A, SSE streaming)
│   │       ├── company.py      # /company/{ticker}  (scores + evidence)
│   │       ├── compare.py
│   │       └── health.py
│   │
│   ├── ingestion/
│   │   ├── loaders.py          # PDF → structured docs (layout + tables)
│   │   ├── chunker.py          # section-aware, parent-child chunks
│   │   ├── metadata.py         # company, doc_type, fy, quarter, page, section
│   │   ├── embed_index.py      # embed + upsert to Qdrant (dense + sparse)
│   │   └── pipeline.py         # CLI: `finalytics ingest ./data/curated`
│   │
│   ├── rag/
│   │   ├── query_transform.py  # rewrite, HyDE (optional), decomposition
│   │   ├── retriever.py        # hybrid (dense+BM25) + RRF fusion + filters
│   │   ├── reranker.py         # cross-encoder bge-reranker-v2-m3
│   │   ├── compressor.py       # extractive context compression
│   │   ├── generator.py        # grounded gen, Pydantic-structured citations
│   │   └── guards.py           # faithfulness / groundedness gate
│   │
│   ├── quant/
│   │   ├── features.py         # ratio computation from statements
│   │   ├── normalize.py        # cross-sectional z-score / percentile by sector
│   │   ├── scores.py           # 6 sub-scores + composite + conviction
│   │   ├── backtest.py         # rank-IC vs forward returns
│   │   └── volatility.py       # (optional) GARCH vol forecast
│   │
│   ├── agents/
│   │   ├── graph.py            # LangGraph: supervisor + nodes + state
│   │   ├── state.py            # typed AgentState (TypedDict)
│   │   ├── nodes.py            # rag_node, quant_node, market_node, compose_node
│   │   └── memory.py           # short-term (thread) + episodic (sqlite) memory
│   │
│   ├── market/
│   │   └── prices.py           # yfinance / nsepython; cached
│   │
│   ├── eval/
│   │   ├── golden_set.jsonl    # 60–100 curated Q/A with gold chunk_ids
│   │   ├── retrieval_eval.py   # Recall@k, MRR, Hit@k
│   │   ├── generation_eval.py  # Ragas: faithfulness, relevance, ctx precision
│   │   └── report.py           # writes eval/REPORT.md
│   │
│   └── tests/                  # pytest — real assertions
│
├── frontend/                   # Next.js (App Router) + Tailwind + shadcn/ui
│   ├── app/
│   ├── components/             # ScoreGauge, EvidenceDrawer, CitationChip, ...
│   └── lib/
│
└── data/
    ├── curated/                # source PDFs by company/year  (the corpus)
    ├── backup/                 # ← all currently collected statements, preserved
    └── derived/                # parsed json, fundamentals.sqlite, qdrant volume
```

> **Backup requirement honored:** the existing `data/raw/*` and `src/PDFs/*` move untouched into `data/backup/`. Nothing currently collected is deleted; ingestion reads from `data/curated/` (you promote vetted files into it).

---

## 3. Data ingestion architecture

The hard problem in financial RAG is **tables and document structure**, not raw text. Naive `pdfplumber`-then-fixed-500-char-chunks (the v1 approach) destroys exactly the numbers investors care about.

```mermaid
flowchart LR
    PDF[Curated PDF] --> PARSE[Layout-aware parse]
    PARSE --> TXT[Narrative text]
    PARSE --> TBL[Financial tables → structured rows]
    TXT --> CHUNK[Section-aware chunking<br/>parent + child]
    TBL --> FACTS[Extract metrics → SQLite fundamentals]
    CHUNK --> META[Attach metadata]
    META --> EMBED[Dense embed + sparse BM25]
    EMBED --> QDRANT[(Qdrant upsert)]
    FACTS --> SQLITE[(fundamentals.sqlite)]
```

**Choices**
- **Parser:** `Docling` or `unstructured` for layout + table structure; fall back to `pdfplumber` + `Camelot` for stubborn tables. Tables become both (a) markdown chunks for retrieval and (b) parsed rows in SQLite for scoring. This dual path is the key upgrade over v1.
- **Chunking:** **section-aware, parent-child.** Split on report sections (MD&A, Balance Sheet, Auditor's Report, Notes). Retrieve small child chunks for precision, return the parent for context ("small-to-big"). No more blind 500-char windows.
- **Metadata (every chunk):** `company`, `ticker`, `sector`, `doc_type` (annual/quarterly/transcript/presentation), `fiscal_year`, `quarter`, `section`, `page`, `source_file`, `source_url`. This powers metadata filtering — e.g. *"HDFC, annual report, FY2024, only the asset-quality section."*
- **Idempotent + versioned:** content-hash each chunk; re-ingest only changed docs.

---

## 4. RAG pipeline — the core deliverable

```mermaid
flowchart TB
    Q[User query] --> RW[1. Query transform<br/>rewrite + decompose + extract filters]
    RW --> H[2. Hybrid retrieve]
    H --> D[Dense: bge-base k=20]
    H --> S[Sparse: BM25 k=20]
    D & S --> RRF[3. RRF fusion + metadata filter]
    RRF --> RR[4. Rerank: cross-encoder → top 6]
    RR --> CC[5. Context compression<br/>extractive, drop irrelevant sentences]
    CC --> GEN[6. Grounded generation<br/>structured output w/ citations]
    GEN --> FG[7. Faithfulness gate]
    FG -->|pass| OUT[Answer + citations + 'missing info']
    FG -->|fail| ABSTAIN["Abstain / 'insufficient evidence'"]
```

**Each stage, concretely:**

1. **Query transformation** — an LLM call turns "is hdfc risky" into a clean retrieval query, **extracts metadata filters** (company=HDFC), and **decomposes** multi-part questions ("compare X and Y on asset quality" → two sub-queries). HyDE is available but off by default (adds latency; marginal gains on a curated set).
2. **Hybrid retrieval** — Qdrant serves **dense** (bge-base-en-v1.5) + **sparse/BM25** in one query; fuse with **Reciprocal Rank Fusion**. Dense catches paraphrase; sparse catches exact terms like "GNPA", "CRAR", ticker codes — which dense models blur.
3. **Metadata filtering** — applied at the vector-DB level (Qdrant payload filters), so "FY2024 only" doesn't waste the rerank budget on FY2019 chunks.
4. **Reranking** — `bge-reranker-v2-m3` cross-encoder rescores the fused top-40 → keep top 6. Runs on Mac MPS/CPU (a few hundred ms for 40 pairs). Biggest single quality lever after hybrid.
5. **Context compression** — extractive sentence selection to drop irrelevant lines from long chunks. Cuts tokens (latency on local LLM) and sharpens grounding.
6. **Grounded generation with enforced citations** — the generator is given numbered context blocks and must return **Pydantic-structured output**:

```python
class Claim(BaseModel):
    statement: str
    citation_ids: list[int]          # must be non-empty → maps to chunk_ids

class GroundedAnswer(BaseModel):
    summary: str
    claims: list[Claim]
    missing_information: list[str]   # what the corpus does NOT cover
    confidence: Literal["high","medium","low"]
```

Every claim carries ≥1 citation id. `missing_information` is a first-class field — it's what makes the tool honest ("I don't have FY2025 transcripts for this bank").

7. **Faithfulness gate** — a cheap second pass (NLI model or LLM-judge) verifies each claim is entailed by its cited chunks. Unsupported claims are dropped or the answer abstains. **This is the mechanism that delivers your "never generate unsupported claims" requirement** — it's not a prompt wish, it's an enforced check.

**Why a stock is attractive / risky / what's missing** falls out naturally: the Report Composer (§5) runs grounded RAG queries for the bull case, bear case, and explicitly surfaces `missing_information` aggregated across them.

---

## 5. Multi-agent architecture (right-sized)

LangGraph **supervisor** pattern. State is an explicit typed object; the supervisor routes; specialists are tools, not autonomous chatbots.

```mermaid
flowchart TB
    START([Query]) --> SUP{Supervisor<br/>route by intent}
    SUP -->|qualitative / 'why'| RAG[RAG Agent<br/>§4 pipeline]
    SUP -->|numbers / scoring| QUANT[Quant Agent<br/>§6 scores from SQLite]
    SUP -->|price / chart| MKT[Market Agent<br/>yfinance, cached]
    RAG --> COMPOSE[Report Composer]
    QUANT --> COMPOSE
    MKT --> COMPOSE
    COMPOSE --> CHECK{Grounded &<br/>complete?}
    CHECK -->|no, need more| SUP
    CHECK -->|yes| END([Streamed answer + citations + scores])
```

| Agent | Responsibility | Tools | Output |
|---|---|---|---|
| **Supervisor** | Classify intent, plan, route, decide when done | — | routing decisions in state |
| **RAG Agent** | Evidence retrieval + grounded synthesis | retriever, reranker, generator, faithfulness gate | `GroundedAnswer` |
| **Quant Agent** | Compute/return the six factor scores + composite | SQLite fundamentals, `quant.scores` | `ScoreCard` |
| **Market Agent** | Live price/momentum context | `yfinance`/`nsepython`, cache | OHLCV + momentum stats |
| **Report Composer** | Merge evidence + scores into a coherent, cited answer; stream | LLM | final structured report |

**State** (`AgentState` TypedDict): `query`, `rewritten_queries`, `filters`, `retrieved`, `scorecard`, `market`, `draft`, `citations`, `missing`, `iterations`, `route_history`. A recursion cap (e.g. 3) prevents loops.

**Memory**
- **Short-term (thread):** conversation history within a session → follow-ups ("what about its NIM?") resolve against prior turns.
- **Episodic (SQLite):** past queries + which docs answered them → warm-cache retrieval and a "recently researched" list. Keep it simple; vector-memory of conversations is over-engineering for this scope.

This is a *real* multi-agent system (heterogeneous tools, shared typed state, supervised routing, bounded loops) without the theater of eight clones.

---

## 6. Quant & investment intelligence

**Philosophy: glass-box, not black-box.** Scores are deterministic functions of audited financial numbers. The LLM only *narrates* them.

**Six sub-scores (0–100), each from named ratios, normalized cross-sectionally (percentile within sector):**

| Score | Example inputs | Intuition |
|---|---|---|
| **Fundamental Strength** | ROA, ROE, NIM (banks), operating margin | Core profitability |
| **Growth** | revenue/PAT/advances CAGR (3–5y), YoY deltas | Trajectory |
| **Quality** | GNPA/NNPA, provision coverage, accruals, debt/equity, earnings stability | Durability of earnings |
| **Risk** | leverage, CRAR (banks), concentration, beta, GNPA trend | Downside exposure (inverted) |
| **Valuation** | P/E, P/B, EV/EBITDA, dividend yield vs sector | Cheap/expensive *relative to peers* |
| **Momentum** | 3/6/12-mo price return, 50/200-DMA, RSI | Market trend |

**Combination**
```
Composite = Σ wᵢ · sub_scoreᵢ        (weights stated, sector-aware)
Conviction = f(data_completeness, cross-factor_agreement, retrieval_confidence)
```
- **Weighting methodology:** start with documented, defensible priors (Quality 25%, Fundamental 20%, Valuation 20%, Growth 15%, Risk 10%, Momentum 10% — and a **banks-specific weight profile** that up-weights asset quality & CRAR). Then *validate the weights against the backtest* rather than asserting them. State them in the UI.
- **Conviction ≠ score.** A high composite with thin/old data and disagreeing sub-factors → **low conviction**. This surfaces uncertainty honestly and pairs with the RAG `missing_information`.
- **Explainability:** every score is a clickable breakdown — the raw ratio, its sector percentile, the weight, and the source document. No number appears without provenance.

**Validation — this is what separates it from a toy:**
- **Rank-IC backtest:** rank companies by composite at time *t*, correlate with forward 1–4 quarter returns (Spearman). Report the IC and its decay. **Be explicit about the small-sample caveat** (curated corpus ≈ 15–20 names) — *acknowledging the limitation is itself a senior signal.*
- Sub-score → forward-return IC individually, to justify (or down-weight) each factor.

---

## 7. Prediction — my recommendation: mostly don't

**Price forecasting: do not build it.** (Reasons in §0.) Claiming price prediction in a portfolio project is a liability with sophisticated reviewers.

**What's defensible if you want a "prediction" story:**
- **Volatility forecasting via GARCH(1,1)** — statistically legitimate, well-understood, and genuinely useful for the Risk score. Small, honest, correct.
- **Factor backtesting (§6)** — "predicting" relative performance via factor ranking, evaluated honestly with rank-IC. This is real quant work and reads far better than an LSTM price chart.

**If a reviewer insists on a model comparison**, the honest framing is: *XGBoost/LightGBM* for tabular factor→forward-return classification (interpretable, fast, the right tool); *LSTM/TFT/Transformers* are **overkill and overfit** on the data volumes a retail platform has — name them only to explain *why you rejected them*. Knowing what *not* to use is the senior signal.

---

## 8. Model selection & rationale (Mac-first)

| Role | Local (default, on your Mac) | Cloud fallback | Why |
|---|---|---|---|
| **Generation** | `Qwen2.5-14B-Instruct` (q4, ~9 GB) if ≥ 32 GB RAM; else `Llama-3.1-8B-Instruct` (q4, ~5 GB) | **Claude (latest)** via API | Qwen2.5 is excellent at structured output + tables (finance-critical). One env flag swaps to Claude when demo quality matters. |
| **Embeddings** | `bge-base-en-v1.5` (sentence-transformers, MPS) | — | Strong retrieval/size trade-off; runs comfortably on Metal. |
| **Reranker** | `bge-reranker-v2-m3` (cross-encoder) | Cohere Rerank (optional) | Biggest quality-per-effort lever after hybrid retrieval. |
| **Faithfulness** | small NLI model or local LLM-judge | Claude Haiku-class | Cheap entailment check per claim. |

**On AWS/Azure free tier — the honest answer:** they **cannot** run any of the local models. Free-tier VMs have ~1 GB RAM. Your two real options are (1) **run everything on the MacBook** (recommended — it's the whole "local inference" story), or (2) **app on free hosting + LLM via hosted API** (frontend on Vercel free, API on Render/Fly free tier *without* a local model, generation via Claude API). GPU cloud (a few $/hr) is only worth it if you later want vLLM + a 70B — out of scope here.

---

## 9. Database schema

**SQLite — `fundamentals.sqlite`** (structured facts & scores; trivially portable, zero-ops):

```sql
companies(ticker PK, name, sector, exchange, isin)

statements(                          -- one row per metric per period
  id PK, ticker FK, statement_type,  -- balance_sheet | income | cashflow
  fiscal_year, quarter,
  metric, value, unit,
  source_file, page,                 -- provenance for every number
  ingested_at)

ratios(ticker, fiscal_year, quarter, ratio_name, value, percentile_sector)

scores(                              -- computed, with audit trail
  ticker, as_of_date,
  fundamental, growth, quality, risk, valuation, momentum,
  composite, conviction,
  weights_json,                      -- exact weights used
  inputs_json)                       -- raw inputs → full explainability

prices(ticker, date, open, high, low, close, volume)

documents(doc_id PK, ticker, doc_type, fiscal_year, quarter,
          source_file, source_url, sha256, ingested_at)

queries(id, ts, query, route, answer_id)   -- episodic memory
```

**Qdrant — collection `financial_chunks`:**
```
vector: dense (bge-base, 768d) + sparse (BM25)
payload: chunk_id, doc_id, ticker, sector, doc_type, fiscal_year,
         quarter, section, page, parent_id, text
```
Payload indexes on `ticker`, `doc_type`, `fiscal_year` → fast metadata filtering.

---

## 10. Frontend / UX

**Aesthetic:** Bloomberg's data density × Stripe's cleanliness × Linear's restraint. **Light + dark**, both first-class. Typeface: **Inter** (UI) + **IBM Plex Mono** (figures). Restrained palette — one accent (a deep teal or indigo), semantic green/red reserved *only* for actual financial up/down. **No purple gradients, no neon, no glassmorphism.**

**Stack:** Next.js (App Router) + TypeScript + Tailwind + **shadcn/ui** + **Recharts/visx** + TanStack Query + SSE for streaming tokens. (Strong, current resume signal; clean component story.)

**Key screens (wireframe intent):**

```
┌── Company · HDFC Bank ──────────────────────────────────────┐
│  HDFC BANK   NSE:HDFCBANK   Banking          ▓ Composite 78  │
│  ─────────────────────────────────────────  Conviction: Med │
│  [Fundamental 82][Growth 71][Quality 88][Risk 65][Val 60]    │  ← click any → breakdown drawer
│                                                              │
│  ┌ Why attractive ─────────┐  ┌ Why risky ────────────────┐ │
│  │ • GNPA ↓ to 1.24% ¹      │  │ • Post-merger CRAR dip ³   │ │  ← every bullet = citation chip
│  │ • ROA 1.95% vs sec 1.2%² │  │ • NIM compression risk ⁴   │ │
│  └─────────────────────────┘  └────────────────────────────┘ │
│  Missing: FY2025 transcript not in corpus                    │  ← honesty, surfaced
│  ┌ Price (1Y) ───────────────────────────────────────────┐  │
│  │  ╱╲    ╱╲╱                                              │  │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘

Evidence drawer (slides in on citation click):
┌ Source ¹ · HDFC Annual Report FY2024 · p.142 · Asset Quality ┐
│ "Gross NPA ratio improved by 301 bps YoY to 1.24%…"          │
│ [Open PDF at page]   relevance 0.91                          │
└──────────────────────────────────────────────────────────────┘
```

- **Research/Q&A:** ChatGPT-style input → streamed grounded answer with inline **citation chips**; an **evidence drawer** shows the exact source text + page + relevance; `missing_information` rendered as a muted callout.
- **Compare:** side-by-side scorecards + ratio table for 2–3 names.
- **Explainable-AI visualizations:** score = horizontal contribution bars (weight × sub-score); retrieval trace = ranked sources with dense/sparse/rerank contributions. **Traceability is the product**, not a footnote.

---

## 11. Deployment

**Primary — local on the Mac (the showcase config):**
```
Ollama (native, Metal)  ┐
docker-compose:         ├─ FastAPI (8000) ── Qdrant (6333) ── Next.js (3000)
  api, qdrant, frontend ┘
```
One `make dev`. Ollama runs natively (Docker can't use Metal). For a *live* remote demo: `cloudflared`/`ngrok` tunnel to the Mac.

**Resource estimates (Mac):**
| Component | RAM | Disk |
|---|---|---|
| Qwen2.5-14B q4 | ~10 GB | ~9 GB |
| (or Llama-3.1-8B q4) | ~6 GB | ~5 GB |
| bge embed + reranker | ~2 GB | ~1.5 GB |
| Qdrant (20 companies, ~30k chunks) | ~0.5 GB | < 1 GB |
| App + Node | ~1 GB | — |
| **Total (14B path)** | **~14 GB** | **~12 GB** | → comfortable on a 32 GB Mac; use the 8B path on 16 GB. |

**Always-on hosted demo (no GPU):** Frontend → **Vercel free**. API → **Render/Fly free tier**, generation via **Claude API** (local-model path disabled by flag). Honest and cheap.

---

## 12. Evaluation

**A real eval harness is itself a portfolio differentiator** — most candidate projects have none.

- **Golden set:** 60–100 Q/A authored against the curated corpus, each tagged with gold `chunk_id`s and a reference answer. Lives in `eval/golden_set.jsonl`.
- **Retrieval:** Recall@k, Precision@k, **MRR**, Hit@k — before vs after reranking, to *quantify* the rerank lift.
- **Generation (Ragas):** **faithfulness**, answer relevance, context precision/recall.
- **Investment scoring:** rank-IC of composite & each sub-score vs forward returns; weight sensitivity. Caveat the small sample explicitly.
- **CI gate:** eval runs in CI; a regression in faithfulness or Recall@k fails the build. `eval/REPORT.md` is regenerated and committed — reviewers can *see* the numbers.

---

## 13–15. Roadmap, risks, scaling

### MVP (the thing to actually finish — ~3–4 focused weeks)
*Scope:* **15–20 banks/large-caps**, curated PDFs.
1. Ingestion (layout + table parsing) → Qdrant + SQLite.
2. RAG pipeline §4 end-to-end **with enforced citations + faithfulness gate**.
3. Six-factor scoring + composite + conviction, computed from SQLite.
4. Two frontend screens — **Research/Q&A** and **Company page** — polished, light+dark, with the evidence drawer.
5. Eval harness with published numbers.

**MVP definition of done:** ask "Why is HDFC's asset quality improving?" → streamed, cited answer with an evidence drawer + a company scorecard you can drill into, **running fully on the Mac**, with an eval report showing the retrieval/faithfulness numbers.

### Phase 2 (depth)
LangGraph multi-agent orchestration; Compare screen; query decomposition + HyDE; GARCH volatility; backtest dashboard.

### Phase 3 (breadth — only if time)
More sectors; earnings-call transcripts; portfolio view; sector indices.

### Roadmap (Gantt)
```mermaid
gantt
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d
    section MVP
    Ingestion + parsing      :a1, 2026-06-23, 7d
    RAG pipeline + citations :a2, after a1, 8d
    Scoring engine           :a3, after a1, 6d
    Frontend (2 screens)     :a4, after a2, 7d
    Eval harness             :a5, after a3, 4d
    section Phase 2
    LangGraph agents         :b1, after a4, 7d
    Compare + GARCH + backtest:b2, after a5, 7d
```

### Risk analysis
| Risk | Likelihood | Mitigation |
|---|---|---|
| **Scope creep** (the brief's breadth) | High | This doc's §0 cuts; MVP gate; "future scope" parking lot. *The #1 project killer.* |
| Table extraction errors → wrong scores | Med-High | Dual path (markdown + parsed rows); spot-check vs source; show provenance so errors are catchable. |
| Local LLM latency on Mac | Med | 8B default for speed; Claude fallback for demos; compression + small top-k. |
| Hallucinated numbers | Med | Numbers come from SQLite, not the LLM; faithfulness gate; abstain path. |
| Data licensing / scraping | Low (curated) | Curated, attributed public filings only; no live scraping in MVP. |
| Regulatory framing (SEBI RA) | Low (portfolio) | "Analysis + evidence," not "recommendations"; visible disclaimer. |

### Scaling strategy (the "if it were real" answer)
Embedded → **Qdrant cluster**; ingestion → a **queue + workers** for nightly filings; **caching** (query + embedding + price); **vLLM on a GPU server** for the 70B path (the *only* place vLLM belongs); **eval gates in CI** as the quality ratchet; sharding the vector store by sector. Notably: the local-first architecture scales *up* cleanly because storage and orchestration are already decoupled from the model.

---

## Appendix — what carried over vs. what's gone from v1

**Kept:** modular `src/` instinct, the idea of bank profiles/scoring, the curated PDF corpus (→ `data/backup/`).
**Gone:** `simulated_answers.py` (fabricated answers — the v1 trust-killer), the hardcoded `/api/report` sample profile, wide-open CORS, the "LLM-driven risk" mislabel (it was sklearn heuristics), unsanitized `innerHTML`, and the price-prediction ambitions.
**The throughline of the rebuild:** *every number traces to a source, every claim traces to a chunk, every score shows its math.* That single invariant is the resume story.
