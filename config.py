"""
Configuration module for the Deep Search Agent.

Loads the OpenAI API key from the environment variable
`BROJS_PAT_TOKEN`. Raises an exception if the key is missing.
"""

import os
from dotenv import load_dotenv

# Load .env file if present
load_dotenv()

# Retrieve the API key
BROJS_PAT_TOKEN = os.getenv("BROJS_PAT_TOKEN")

if not BROJS_PAT_TOKEN:
    raise RuntimeError(
        "Environment variable BROJS_PAT_TOKEN is not set. "
        "Please set it to your OpenAI API key."
    )
