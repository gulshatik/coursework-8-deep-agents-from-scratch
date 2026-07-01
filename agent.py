"""
DeepSearchAgent implementation.

The agent uses LangGraph to orchestrate an LLM, a web‑search tool,
and a file‑creation tool.  After the task is finished it exports
all virtual files to the real filesystem.
"""

from pathlib import Path
from typing import Annotated, TypedDict

import requests
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from config import BROJS_PAT_TOKEN
from utils import VirtualFileSystem

# Global reference for the virtual FS used by the create_file tool
_virtual_fs: VirtualFileSystem | None = None


def web_search(query: str) -> str:
    """
    Simple web search using DuckDuckGo's instant answer API.

    Parameters
    ----------
    query : str
        Search query.

    Returns
    -------
    str
        Summary or snippet from the search results.
    """
    try:
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        abstract = data.get("AbstractText")
        if abstract:
            return abstract
        topics = data.get("RelatedTopics", [])
        if topics:
            return topics[0].get("Text", "No result found.")
        return "No result found."
    except Exception as e:
        return f"Error during web search: {e}"


def create_file(filename: str, content: str) -> str:
    """
    Tool that writes a file to the virtual file system.

    Parameters
    ----------
    filename : str
        Name of the file to create.
    content : str
        File content.

    Returns
    -------
    str
        Confirmation message.
    """
    if _virtual_fs is None:
        return "Virtual file system not initialized."
    _virtual_fs.add_file(filename, content)
    return f"File '{filename}' created."


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


class DeepSearchAgent:
    """
    Deep search agent that can browse the web, create virtual files,
    and export them after completion.
    """

    def __init__(self, output_dir: Path = Path("output")) -> None:
        # LLM configuration
        self.llm = ChatOpenAI(
            base_url="https://llm.brojs.ru/v1/",
            api_key=BROJS_PAT_TOKEN,
            model="openai/gpt-oss-20b",
            temperature=0.1,
        )

        # Memory for conversation state
        self.memory = MemorySaver()

        # Virtual file system
        self.virtual_fs = VirtualFileSystem()
        global _virtual_fs
        _virtual_fs = self.virtual_fs

        # Build the LangGraph
        builder = StateGraph(State)

        def call_model(state: State):
            try:
                response = self.llm.invoke(state["messages"])
            except Exception as e:
                # Fallback in case of LLM failure
                response = HumanMessage(content=f"Error: {e}")
            return {"messages": [response]}

        builder.add_node("agent", call_model)
        builder.add_node("tools", ToolNode(tools=[web_search, create_file]))
        builder.add_edge(START, "agent")
        builder.add_conditional_edges("agent", tools_condition)
        builder.add_edge("tools", "agent")

        self.graph = builder.compile(checkpointer=self.memory)
        self.output_dir = output_dir

    def run(self, prompt: str) -> dict:
        """
        Execute the agent with the given prompt.

        Parameters
        ----------
        prompt : str
            User prompt.

        Returns
        -------
        dict
            Final state containing the conversation messages.
        """
        config = {"configurable": {"thread_id": "1"}}
        result = self.graph.invoke(
            {"messages": [HumanMessage(content=prompt)]},
            config=config,
        )
        # Export virtual files after completion
        self.virtual_fs.export_to_disk(self.output_dir)
        return result
