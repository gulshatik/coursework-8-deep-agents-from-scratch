"""
Entry point for the Deep Search Agent demo.
"""

from pathlib import Path

from agent import DeepSearchAgent

def main() -> None:
    # Instantiate the agent
    agent = DeepSearchAgent(output_dir=Path("output"))

    # Sample prompt that triggers web search and file creation
    prompt = (
        "Write a short article about the history of the Python programming language "
        "and save it as python_history.md. The article should be about 300 words."
    )

    # Run the agent
    result = agent.run(prompt)

    # Print the final AI message
    ai_message = result["messages"][-1]
    print("\n=== Agent Response ===")
    print(ai_message.content)

    # Confirmation of file export
    print(f"\nVirtual files exported to: {agent.output_dir.resolve()}")


if __name__ == "__main__":
    main()
