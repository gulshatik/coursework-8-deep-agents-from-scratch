# Deep Search Agent

This project implements a deep search agent using LangGraph and LangChain.  
The agent can:

1. Search the web (via DuckDuckGo API).
2. Create virtual files in memory.
3. Export those files to the real filesystem after the task is finished.

## How to run

```bash
# Install dependencies
pip install -r requirements.txt

# Set your OpenAI API key
export BROJS_PAT_TOKEN=your_api_key_here

# Run the demo
python main.py
```

The demo will generate a file `python_history.md` in the `output/` directory.
