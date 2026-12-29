# QASpark — AI Tool Calling Under Test

A practical Python project demonstrating Gemini function calling, AI tool integration and QA validation.

## Article & Video Demo

- **Read the full engineering breakdown on Medium:** [Your AI Agent Passed 13 Tests. But Did It Actually Use the Right Tool?](https://medium.com/@sha.jamdar/your-ai-agent-passed-13-tests-but-did-it-actually-use-the-right-tool-69f85833b55d)
- **Watch the quick demo on YouTube:** [YouTube Short](https://youtube.com/shorts/zs3jm-R62kI)


## Project Objective

Build an AI-powered order lookup application using Python and Google Gemini, then validate its tool-calling behavior using automated tests and real-model evaluation.

## Architecture

User Question → Gemini → Function Calling → Python Tool → Order Data → Gemini Response

## Technology Stack

- Python
- Google Gemini API
- Google GenAI SDK
- Pytest
- python-dotenv

## Features

- Gemini function calling
- Python order lookup tool
- Tool selection validation
- Argument validation
- User intent and order ID consistency checks
- Automated QA tests
- Real-model evaluation

## Test Results

### Automated Tests
13 tests passed.

### Real Gemini Evaluation
5 of 5 scenarios passed in the initial experiment.

These results represent a small learning experiment, not a production reliability benchmark.

## Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd qaspark-ai-tool-calling-under-test
```

Create virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure Gemini API:

Copy `.env.example` to `.env` and add your Gemini API key.

## Run Application

```bash
python -m app.ai_agent
```

## Run Automated Tests

```bash
python -m pytest -v
```

## Run Real-Model Evaluation

```bash
python -m evaluation.evaluate_real_model
```

## Learning Focus

This project explores the intersection of:

- AI application engineering
- Python development
- AI tool calling
- Quality engineering
- LLM behavior evaluation
- Forward Deployed Engineering mindset

## Limitations

This is a learning prototype using mock order data and a single tool. It does not establish production readiness or comprehensive AI reliability.
