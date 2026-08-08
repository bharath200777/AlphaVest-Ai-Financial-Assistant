# AI Investment & Financial Research Assistant

## Project Background

Build an AI Investment & Financial Research Assistant for a fictional
financial consulting and investment advisory company called AlphaVest Capital.

The system should automate financial research performed by investment analysts.

## Main Objective

The application must:

1. Perform financial research
2. Search the internet
3. Research companies
4. Read uploaded annual reports
5. Analyze quarterly reports
6. Compare multiple companies
7. Generate financial calculations
8. Remember investor preferences
9. Generate structured investment reports
10. Generate executive summaries
11. Send reports through Gmail
12. Run through Streamlit

## Required Agents

1. Financial Research Coordinator
2. Financial News Agent
3. Company Research Agent
4. PDF / Annual Report Agent
5. Email Agent

## Required Technologies

- Python
- LangChain
- Streamlit
- Pydantic
- ChromaDB
- SQLite
- Internet Search
- Wikipedia
- Python financial calculation tools
- Gmail API

## Required LangChain Features

- ChatPromptTemplate
- RunnableLambda
- RunnableParallel
- RunnableBranch
- create_agent
- Custom tools
- Structured output
- ChromaDB Retriever
- Memory

## Financial Calculations

The system must support:

- Revenue growth percentage
- CAGR
- ROI
- Financial comparisons
- Comparison tables

## RAG Documents

Users must be able to upload:

- Annual Reports
- Quarterly Reports
- Investor Presentations
- Financial Statements

The application must process uploaded documents and allow
questions to be answered using retrieved document chunks.

## Investment Report Structure

Every investment report must contain:

1. Company Overview
2. Industry
3. Business Model
4. Latest News
5. Strengths
6. Weaknesses
7. Financial Highlights
8. Growth Opportunities
9. Potential Risks
10. Investment Summary
11. Sources

## Memory

Short-term memory:
- Current conversation

Persistent memory:
- Conversation history

Long-term memory:
- Investor name
- Investment interests
- Preferred industries
- Risk profile
- Frequently researched companies

## Streamlit UI

Sidebar:

- Upload Annual Reports
- Upload Quarterly Reports
- Build Knowledge Base
- View Uploaded Reports
- Previous Conversations
- Clear Chat

Main interface:

- Financial AI Chat
- Research Results
- Latest News
- Investment Reports
- Comparison Tables
- Financial Calculations
- Final Recommendation

Expandable sections:

- Latest News
- Retrieved PDF Chunks
- Financial Calculations
- Final Recommendation

Download:

- TXT
- PDF

## Important Safety Requirement

The system is an investment research assistant.

It must distinguish:

- factual information
- retrieved information
- calculated financial metrics
- AI analysis

It must not claim guaranteed returns.

Investment summaries must clearly state that they are research/decision-support
outputs and not guaranteed financial advice.

## Architecture

User
↓
Streamlit UI
↓
Financial Research Coordinator
↓
News Agent
PDF Agent
Research Agent
Email Agent
↓
Financial Memory Layer
↓
SQLite + Long-Term Memory
↓
ChromaDB RAG