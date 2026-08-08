# 🏛️ AlphaVest Capital — AI Investment & Financial Research Assistant

An AI-powered multi-agent system that automates financial research for investment analysts. Built with **LangChain**, **Streamlit**, **ChromaDB**, and **OpenAI**.

## Features

- 🔍 **Internet Research** — Search the web for financial news, company data, and market trends
- 📄 **PDF Document Analysis** — Upload and query annual reports, quarterly reports, and financial statements via RAG
- 📊 **Financial Calculations** — Revenue growth, CAGR, ROI, and multi-company comparisons
- 📝 **Structured Reports** — Generate 11-section investment research reports with safety disclaimers
- 🧠 **Memory** — Short-term, persistent, and long-term investor preference memory
- 📧 **Email Delivery** — Send reports via Gmail API
- ⬇️ **Export** — Download reports as TXT or PDF

## Architecture

```
User → Streamlit UI → Financial Research Coordinator
                          ├── News Agent (Tavily + Wikipedia)
                          ├── Research Agent (Search + Financial Calc)
                          ├── PDF Agent (ChromaDB RAG)
                          └── Email Agent (Gmail API)
                      ↕
              Memory Layer (SQLite)
                      ↕
              ChromaDB Vector Store
```

## Quick Start

### 1. Prerequisites

- Python 3.10+
- OpenAI API key
- Tavily API key (free tier available at [tavily.com](https://tavily.com))

### 2. Installation

```bash
# Clone the repository
cd AI-Investment-Financial-Research

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy the environment template
copy .env.example .env

# Edit .env with your API keys
# Required: OPENAI_API_KEY, TAVILY_API_KEY
```

### 4. Run

```bash
streamlit run app.py
```

## Project Structure

```
├── app.py                    # Streamlit entry point
├── config/settings.py        # Pydantic settings (loads .env)
├── agents/                   # LangChain agents
│   ├── coordinator.py        # Orchestrator (RunnableBranch + RunnableParallel)
│   ├── news_agent.py         # Financial news search
│   ├── research_agent.py     # Company research
│   ├── pdf_agent.py          # PDF/RAG document Q&A
│   └── email_agent.py        # Gmail delivery
├── tools/                    # Custom LangChain tools
│   ├── search_tools.py       # Tavily internet search
│   ├── wiki_tools.py         # Wikipedia lookup
│   ├── financial_tools.py    # CAGR, ROI, revenue growth
│   ├── pdf_tools.py          # PDF text extraction
│   └── gmail_tools.py        # Email sending
├── chains/                   # LCEL chains
│   ├── report_chain.py       # 11-section report generation
│   ├── comparison_chain.py   # Multi-company comparison
│   └── summary_chain.py      # Executive summary
├── rag/                      # RAG pipeline
│   ├── document_processor.py # PDF → chunks → ChromaDB
│   └── retriever.py          # ChromaDB retriever
├── memory/                   # Memory layer
│   ├── conversation_memory.py
│   └── investor_profile.py
├── models/                   # Pydantic schemas
│   ├── schemas.py            # Core models
│   └── report_models.py      # Report + comparison models
├── services/                 # External services
│   ├── gmail_service.py      # Gmail OAuth + send
│   └── report_exporter.py    # TXT + PDF export
├── ui/                       # Streamlit components
│   ├── sidebar.py            # Sidebar (upload, KB, history)
│   ├── chat.py               # Chat interface
│   ├── report_display.py     # Report + comparison display
│   └── styles.py             # Custom CSS
└── tests/                    # Unit tests
```

## LangChain Features Used

| Feature | Implementation |
|---------|---------------|
| `ChatPromptTemplate` | All agents and chains |
| `RunnableLambda` | Intent classification, result merging |
| `RunnableParallel` | Fan-out to multiple agents for full reports |
| `RunnableBranch` | Intent-based routing in coordinator |
| `create_react_agent` | All 4 sub-agents |
| Custom `@tool` | 8 custom tools across 5 modules |
| Structured Output | Report, comparison, summary generation |
| ChromaDB Retriever | PDF document Q&A |
| Memory | Buffer window + SQLite persistence |

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

## Safety

All investment reports include mandatory disclaimers stating that outputs are for research/decision-support purposes only and do not constitute guaranteed financial advice. The system clearly distinguishes between factual data, retrieved information, calculated metrics, and AI analysis.

## License

This project is for educational and demonstration purposes.
