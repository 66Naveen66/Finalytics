# ⚡️ FINALYTICS

<div align="center">
  <h3>Next-Generation Financial Intelligence & Competitive Analysis Platform</h3>
  <p>Automate your investment research, analyze bank performance, and track real-time market trends using AI-powered insights.</p>
</div>

---

## 🌟 Overview

**FINALYTICS** is a cutting-edge, production-grade financial platform that leverages **Retrieval-Augmented Generation (RAG)** to instantly extract actionable insights from bank annual reports and financial documents. Moving beyond basic analysis, FINALYTICS features a stunning **Glassmorphism Dashboard** providing real-time market data, AI-driven risk scoring, and temporal financial trends.

Whether you're asking, _"How has HDFC's asset quality changed?"_ or analyzing live stock momentum, FINALYTICS delivers institutional-quality intelligence in milliseconds.

## 🚀 Key Features

*   **🧠 Advanced RAG Engine:** SentenceTransformers + ChromaDB + OpenAI GPT-4 power the core Q&A engine, processing massive annual reports into precise, cited answers.
*   **📊 Premium Glassmorphism UI:** A sleek, dark-themed, responsive HTML/JS/CSS dashboard designed for immersive data visualization and high-stakes demonstrations.
*   **📈 Real-Time Market Data:** Live integration with Yahoo Finance to pull interactive Plotly.js candlestick charts and moving averages.
*   **⚡️ High-Performance Backend:** Driven by a fast, asynchronous **FastAPI** server that seamlessly connects the AI models, vector stores, and the frontend.
*   **📑 PDF Extraction Pipeline:** Automated ingestion of complex financial documents (PyPDF2 + pdfplumber) with semantic chunking.
*   **🤖 AI Risk & News Profiling:** Simulated AI insights, risk scoring, and sentiment analysis for comprehensive bank profiling.

## 🏗️ Architecture & Tech Stack

| Component | Technology |
| :--- | :--- |
| **Frontend UI** | Vanilla HTML5, CSS3 (Glassmorphism), JavaScript (ES6) |
| **Backend API** | FastAPI, Python 3.11+ |
| **Vector Database** | ChromaDB |
| **Embeddings & LLM** | SentenceTransformers (`all-mpnet-base-v2`), OpenAI GPT-4 |
| **Data Viz & Analytics** | Plotly.js, Pandas, yfinance |
| **Document Processing**| PyPDF2, pdfplumber |

## 📂 Project Structure

```text
FINALYTICS/
├── app/
│   ├── api.py                 # Core FastAPI Backend
│   └── streamlit_app.py       # Legacy Streamlit Interface
├── frontend/
│   ├── index.html             # Landing Page
│   ├── dashboard.html         # Main Application Dashboard
│   ├── css/                   # Stylesheets (Glassmorphism)
│   └── js/                    # Frontend Logic (app.js, charts.js, data.js)
├── src/                       # Core Python Modules
│   ├── document_processing/   # PDF text & metric extraction
│   ├── rag/                   # RAG Pipeline (Embedder, Retriever, Generator)
│   ├── market/                # Live stock data fetchers
│   └── reports/               # Automated report generation
├── data/                      # Raw PDFs and ChromaDB embeddings
├── scripts/                   # Ingestion & Evaluation scripts
└── requirements.txt           # Python Dependencies
```

## 🛠️ Quick Start Guide

### 1. Prerequisites
Ensure you have Python 3.11+ installed.

### 2. Installation
Clone the repository and install the required dependencies:

```bash
# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Set up your environment variables for the AI engine:
```bash
cp .env.example .env
# Open .env and add your OPENAI_API_KEY
```

### 4. Running the Platform

**Start the FastAPI Backend:**
```bash
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

**Access the Dashboard:**
Open your browser and navigate to:
👉 `http://localhost:8000/index.html`

## 📊 Data Ingestion (Optional)
If you want to add new bank reports:
1. Place the PDFs in `data/raw/<BankName>/`
2. Run the ingestion pipeline:
```bash
python scripts/ingest_pipeline.py
```

## 🎯 Target Audience
*   **Equity Research Analysts**
*   **Investment Managers**
*   **Financial Data Scientists**
*   **Hackathon Judges & Reviewers**

## 📜 License
Academic & Hackathon Project — All rights reserved.
