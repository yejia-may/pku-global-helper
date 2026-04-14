# PKU Global Helper 🏛️

An AI-powered campus assistant for international exchange students at Peking University's Guanghua School of Management. Built with a Flask backend, Zhipu GLM-4-flash LLM, and a responsive web interface — available 24/7 via both WeChat Official Account and browser.

## Overview

International exchange students at PKU often struggle to get timely answers to campus-related questions due to language barriers and time zone differences. This project addresses that gap by combining a rule-based keyword classification system with a large language model (LLM) to deliver instant, context-aware responses in English.

The system routes incoming queries through two layers:
1. **Keyword-based classification** — maps user input to one of 29 topic-specific guide articles (visa, housing, course enrollment, medical, etc.) using a prioritized keyword matching pipeline
2. **LLM fallback** — for open-ended or unmatched queries, a prompt-engineered GLM-4-flash model generates concise, contextually appropriate responses

## Features

- Natural language query handling in English and Chinese
- Two-tier response system: keyword classification + LLM generation
- Integrated with WeChat Official Account (via XML message routing)
- Standalone web interface accessible on any device
- Knowledge base covering 29 topics extracted and structured from a 50-page institutional guidebook
- Prompt engineering optimized for response latency (under 5 seconds for WeChat API constraints)

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Gunicorn |
| LLM | Zhipu AI GLM-4-flash |
| NLP | Keyword extraction, prompt engineering, rule-based text classification |
| Deployment | Railway (cloud) |
| Messaging | WeChat Official Account API (XML) |
| Frontend | HTML/CSS/JavaScript (custom chat UI) |

## System Architecture

```
User (WeChat / Browser)
        │
        ▼
  Flask Backend (/wechat or /chat)
        │
        ├── Keyword Matcher
        │     └── 29-topic classification → article URL
        │
        └── GLM-4-flash (Zhipu AI)
              └── Prompt-engineered LLM → natural language response
```

## Key Implementation Details

### Text Classification Pipeline
User messages are matched against a curated keyword dictionary (130+ keywords across 29 topic categories). Keywords are sorted by length (longest-first) to prevent partial matches from overriding more specific terms — e.g., `"final exam"` takes precedence over `"exam"`.

```python
def find_article(user_msg):
    msg_lower = user_msg.lower()
    sorted_keywords = sorted(KEYWORD_ARTICLES.keys(), key=len, reverse=True)
    for keyword in sorted_keywords:
        if keyword.lower() in msg_lower:
            return KEYWORD_ARTICLES[keyword]
    return None
```

### Prompt Engineering
The system prompt was iteratively refined to balance response quality and latency. Key constraints: English-only output, 3-sentence maximum, no markdown formatting (for WeChat rendering compatibility), warm and concise tone.

```python
QUICK_KNOWLEDGE = """
You are PKU Global Helper, an assistant for international exchange students
at Peking University Guanghua School of Management. Reply in English,
max 3 sentences, no bullet points, no markdown formatting like **.
...
"""
```

### WeChat API Integration
Incoming messages are parsed from WeChat's XML format, processed, and returned within the 5-second response window required by the WeChat Official Account API.

## Knowledge Base

A structured `guidebook.txt` was built by extracting and reformatting content from a 50-page institutional guidebook into 29 topic sections, including:

Visa Application · Housing Arrangements · Course Enrollment · Tuition & Fees · Bank Account Setup · Medical Insurance · Class Timetable · Examinations · GPA System · Campus Card · Campus Facilities · Library · Clubs · Health & Safety · Internet & Email · Public Transportation · and more.

## Project Structure

```
wechat-ai-assistant/
├── app.py          # Flask backend — WeChat API + web chat endpoint
├── index.html      # Web chat interface
├── guidebook.txt   # Structured knowledge base (29 topics)
├── Procfile        # Gunicorn deployment config
└── requirements.txt
```

## Setup & Deployment

```bash
# Install dependencies
pip install flask zhipuai gunicorn

# Set environment variables
export ZHIPU_API_KEY=your_key
export WECHAT_TOKEN=your_token

# Run locally
python app.py

# Deploy to Railway
# Connect GitHub repo → Railway auto-deploys on push
```

## Results

- Successfully deployed and serving live queries via WeChat and web browser
- Covers 29 topic categories with 130+ keyword triggers
- Average response time: 3–8 seconds for LLM queries; instant for keyword matches
- Used by PKU Guanghua international exchange students

## Author

Developed independently as a student initiative to support international exchange student integration at PKU Guanghua School of Management.
