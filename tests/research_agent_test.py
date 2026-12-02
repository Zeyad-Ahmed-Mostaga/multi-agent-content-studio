
from pprint import pprint

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from supervisor_multi_agent.agents.researcher import build_researcher_agent


def test_researcher():
    researcher = build_researcher_agent()

    topic = (
        "How is Agentic AI changing modern software engineering, "
        "particularly in software development workflows?"
    )

    print("\n" + "=" * 70)
    print("RESEARCHER TEST")
    print("=" * 70)
    print(f"\nResearch Topic:\n{topic}")

    result = researcher.invoke({
        "messages": [
            HumanMessage(content=f"Research this topic: {topic}")
        ]
    })

    report = result.get("structured_response")

    print("\n" + "=" * 70)
    print("RESEARCH REPORT")
    print("=" * 70)

    if report is None:
        print("No structured response was returned.")
        pprint(result)
        return

    print(report.model_dump_json(indent=2))

    # Count actual tool calls from the conversation messages
    search_calls = 0
    extract_calls = 0
    total_tool_calls = 0

    for message in result.get("messages", []):
        if isinstance(message, AIMessage):
            for tool_call in message.tool_calls:
                total_tool_calls += 1

                if tool_call["name"] == "search_web":
                    search_calls += 1
                elif tool_call["name"] == "extract_webpages":
                    extract_calls += 1

    print("\n" + "=" * 70)
    print("TOOL USAGE")
    print("=" * 70)
    print(f"Search calls: {search_calls}")
    print(f"Extract calls: {extract_calls}")
    print(f"Total tool calls: {total_tool_calls}")

    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    assert report.topic, "Research topic is missing."
    assert report.summary, "Research summary is missing."
    assert isinstance(report.findings, list), "Findings must be a list."
    assert isinstance(report.sources, list), "Sources must be a list."

    assert search_calls <= 2, "Search limit exceeded."
    assert extract_calls <= 2, "Extract limit exceeded."

    print("ResearchReport structure: PASSED")
    print("Tool limits: PASSED")


if __name__ == "__main__":
    test_researcher()
