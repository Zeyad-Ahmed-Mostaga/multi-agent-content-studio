
from langchain_core.messages import HumanMessage

from supervisor_multi_agent.agents.supervisor import (
    build_supervisor_agent,
)


def main():
    # Build the supervisor graph
    supervisor = build_supervisor_agent()

    # Keep the same conversation thread during this session
    config = {
        "configurable": {
            "thread_id": "thread_test_001",
        },
        "recursion_limit": 50,
    }

    print("=" * 60)
    print("SUPERVISOR MULTI-AGENT SYSTEM")
    print("=" * 60)
    print("Type 'exit' or 'quit' to end the conversation.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        try:
            result = supervisor.invoke(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config=config,
            )

            # Get the latest response
            last_message = result["messages"][-1]

            print("\nAssistant:")
            print(last_message.content)
            print()

        except Exception as e:
            print(f"\nError: {type(e).__name__}: {e}\n")


if __name__ == "__main__":
    main()
