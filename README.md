# Neco Code

A small coding agent for your terminal, written in Python. Chat with Claude and let it read, list and edit files in your project.

## Setup

```bash
git clone https://github.com/bahriddeen/neco-code.git
cd neco-code
python3 -m venv venv
source venv/bin/activate
pip install anthropic pydantic termcolor
export ANTHROPIC_API_KEY="your-api-key"
```

## Run

```bash
python main.py
```

Press `Ctrl-D` or send an empty line to quit.

> Neco Code edits files without asking first, so run it in a folder you have under version control.

## How it works

- `main.py`: the agent loop. It sends the chat to Claude, runs the tools Claude asks for and sends the results back.
- `tools.py`: the tools, `read_file`, `list_files` and `edit_file`.

Inspired by [How to Build an Agent](https://ampcode.com/notes/how-to-build-an-agent).
