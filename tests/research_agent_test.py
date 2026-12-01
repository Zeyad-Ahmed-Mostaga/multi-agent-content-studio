from pprint import pprint
from pydantic import BaseModel

from supervisor_multi_agent.agents.researcher import (
    build_researcher_agent,
    ResearchReport,
)


def main() -> None:
    researcher_agent = build_researcher_agent()

    print("\n" + "=" * 70)
    print("RESEARCHER AGENT CREATED SUCCESSFULLY")
    print("=" * 70)

    results = researcher_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Conduct research on LangChain agent architecture, "
                        "focusing on create_agent, middleware, tool execution, "
                        "and its relationship with LangGraph."
                    ),
                }
            ]
        }
    )

    print("\n" + "=" * 70)
    print("FINAL STATE OVERVIEW")
    print("=" * 70)
    print(f"\nAvailable state keys: {list(results.keys())}")

    print("\n" + "=" * 70)
    print("STRUCTURED RESEARCH REPORT")
    print("=" * 70)

    report = results.get("structured_response")

    if isinstance(report, ResearchReport):
        print(f"\nTopic:\n{report.topic}")
        print(f"\nSummary:\n{report.summary}")

        for index, finding in enumerate(report.findings, start=1):
            print(f"\n{'-' * 60}")
            print(f"Finding #{index}")
            print("-" * 60)
            print(f"\n{finding.finding}")

            print("\nSources:")
            for source in finding.sources:
                print(f"  - {source}")

    elif isinstance(report, BaseModel):
        pprint(report.model_dump(), sort_dicts=False, width=100)

    elif isinstance(report, dict):
        pprint(report, sort_dicts=False, width=100)

    else:
        print("No structured response returned.")
        print(f"Response type: {type(report).__name__}")

    print("\n" + "=" * 70)
    print("AGENT EXECUTION TRACE")
    print("=" * 70)

    messages = results.get("messages", [])

    for index, message in enumerate(messages, start=1):
        print(f"\n{'-' * 70}")
        print(f"MESSAGE #{index}")
        print("-" * 70)
        print(f"Type: {type(message).__name__}")

        print("\nContent:")
        pprint(message.content, sort_dicts=False, width=100)

        tool_calls = getattr(message, "tool_calls", [])
        if tool_calls:
            print("\nTool Calls:")

            for call_index, tool_call in enumerate(tool_calls, start=1):
                print(f"\n  Tool Call #{call_index}")
                print(f"  Name: {tool_call.get('name')}")
                print("  Arguments:")
                pprint(tool_call.get("args", {}), sort_dicts=False, width=100)

        if getattr(message, "type", None) == "tool":
            print(f"\nTool Name: {message.name}")
            print(f"Tool Call ID: {message.tool_call_id}")

    print("\n" + "=" * 70)
    print("EXECUTION SUMMARY")
    print("=" * 70)
    print(f"Total messages: {len(messages)}")
    print(f"Structured output available: {report is not None}")

    print("\n" + "=" * 70)
    print("EXECUTION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()