# Anthropic Course

This repository is for my studies. Here I practice the **Building with the Claude API** course from [Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api).

I follow the course lesson by lesson and write small Python scripts to test what I learn.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in your keys in `.env`, then run any lesson:

```bash
python src/1-accessing-claude/lesson3.py
```

## Module 7 (MCP)

This module is a single app (`src/7-mcp/`), not one script per lesson. `main.py` is the CLI chat client, and it starts `mcp_server.py` on its own.

Run the CLI chat:

```bash
python src/7-mcp/main.py
```

Inspect the server in the browser with the MCP Inspector (needs Node.js 22.19+):

```bash
npx @modelcontextprotocol/inspector mcp run src/7-mcp/mcp_server.py
```
