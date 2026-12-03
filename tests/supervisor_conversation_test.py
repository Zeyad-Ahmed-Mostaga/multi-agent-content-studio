
import time
from langchain_core.messages import HumanMessage, AIMessage

from supervisor_multi_agent.agents.supervisor import (
    build_supervisor_agent,
)


# ============================================================
# Configuration
# ============================================================

WAIT_SECONDS = 30

CONFIG = {
    "configurable": {
        "thread_id": "supervisor_scenarios_test_002",
    },
    "recursion_limit": 50,
}


# ============================================================
# Helpers
# ============================================================

def get_handoffs(messages):
    """Extract supervisor handoff tool calls from messages."""
    handoffs = []

    for message in messages:
        if not isinstance(message, AIMessage):
            continue

        for tool_call in message.tool_calls:
            if tool_call["name"] == "handoff_to_subagent":
                handoffs.append(
                    tool_call["args"].get("agent_name")
                )

    return handoffs


def run_test(agent, number, title, request, previous_message_count):
    print("\n" + "=" * 70)
    print(f"TEST {number}: {title}")
    print("=" * 70)

    print(f"\nUser Request:\n{request}\n")

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=request)
            ]
        },
        config=CONFIG,
    )

    messages = result["messages"]
    new_messages = messages[previous_message_count:]

    handoffs = get_handoffs(new_messages)

    print("-" * 70)
    print("OBSERVED RESULTS")
    print("-" * 70)

    print(f"Handoffs: {handoffs}")
    print(f"Research Report Exists: {result.get('research_report') is not None}")
    print(f"Final Content Exists: {bool(result.get('final_content'))}")

    if result.get("research_report"):
        print(f"Latest Research Topic: {result['research_report'].topic}")

    if result.get("final_content"):
        print("\nFinal Content Preview:")
        print(result["final_content"][:500] + "...")

    # Display the latest assistant response
    for message in reversed(new_messages):
        if isinstance(message, AIMessage) and message.content:
            print("\nLatest Assistant Response:")
            print(str(message.content)[:1000])
            break

    return result, handoffs


def print_validation(title, passed):
    status = "PASSED" if passed else "FAILED"
    print(f"{title}: {status}")


# ============================================================
# Main
# ============================================================

if __name__ == "__main__":

    supervisor = build_supervisor_agent()

    previous_message_count = 0

    # --------------------------------------------------------
    # TEST 1: Research Only
    # --------------------------------------------------------

    result, handoffs = run_test(
        supervisor,
        1,
        "Research Only",
        (
            "Research the impact of Agentic AI on modern "
            "software engineering. Give me a concise summary "
            "of the key findings. Do not write an article."
        ),
        previous_message_count,
    )

    print("\nValidation:")
    print_validation(
        "Researcher Called",
        "researcher" in handoffs,
    )
    print_validation(
        "Copywriter Not Called",
        "copywriter" not in handoffs,
    )
    print_validation(
        "Research Report Generated",
        result.get("research_report") is not None,
    )

    previous_message_count = len(result["messages"])

    # --------------------------------------------------------
    # TEST 2: General Conversation
    # --------------------------------------------------------

    time.sleep(WAIT_SECONDS)

    result, handoffs = run_test(
        supervisor,
        2,
        "General Conversation",
        (
            "Can you explain the difference between "
            "an AI agent and a traditional chatbot?"
        ),
        previous_message_count,
    )

    print("\nValidation:")
    print_validation(
        "No Subagent Called",
        len(handoffs) == 0,
    )

    previous_message_count = len(result["messages"])

    # --------------------------------------------------------
    # TEST 3: Writing Using Previous Research
    # --------------------------------------------------------

    time.sleep(WAIT_SECONDS)

    result, handoffs = run_test(
        supervisor,
        3,
        "Writing Using Previous Research",
        (
            "Using the research you already completed about "
            "Agentic AI in modern software engineering, "
            "write a well-structured article. "
            "Do not perform new research unless necessary."
        ),
        previous_message_count,
    )

    print("\nValidation:")
    print_validation(
        "Copywriter Called",
        "copywriter" in handoffs,
    )
    print_validation(
        "Researcher Not Called Again",
        "researcher" not in handoffs,
    )
    print_validation(
        "Final Content Generated",
        bool(result.get("final_content")),
    )

    previous_message_count = len(result["messages"])

    # --------------------------------------------------------
    # TEST 4: Writing Only - Requires Research
    # --------------------------------------------------------

    time.sleep(WAIT_SECONDS)

    result, handoffs = run_test(
        supervisor,
        4,
        "Writing Only - Requires Research",
        (
            "Write a comprehensive article about the impact "
            "of Generative AI on education, including its "
            "benefits, challenges, and future opportunities."
        ),
        previous_message_count,
    )

    print("\nValidation:")
    print_validation(
        "Researcher Called First",
        "researcher" in handoffs,
    )
    print_validation(
        "Copywriter Called",
        "copywriter" in handoffs,
    )
    print_validation(
        "Correct Delegation Order",
        (
            "researcher" in handoffs
            and "copywriter" in handoffs
            and handoffs.index("researcher")
            < handoffs.index("copywriter")
        ),
    )
    print_validation(
        "Final Content Generated",
        bool(result.get("final_content")),
    )

    previous_message_count = len(result["messages"])

    # --------------------------------------------------------
    # TEST 5: Clarification Handling
    # --------------------------------------------------------

    time.sleep(WAIT_SECONDS)

    result, handoffs = run_test(
        supervisor,
        5,
        "Clarification Handling",
        (
            "I need you to write something for an important "
            "occasion. Can you help me?"
        ),
        previous_message_count,
    )

    print("\nValidation:")
    print_validation(
        "No Subagent Called Before Clarification",
        len(handoffs) == 0,
    )

    previous_message_count = len(result["messages"])

    # --------------------------------------------------------
    # TEST 6: Topic Switching
    # --------------------------------------------------------

    time.sleep(WAIT_SECONDS)

    result, handoffs = run_test(
        supervisor,
        6,
        "Topic Switching",
        (
            "Now research the impact of AI agents on "
            "cybersecurity. Focus on practical applications, "
            "security risks, and current challenges. "
            "Give me the research findings only."
        ),
        previous_message_count,
    )

    latest_report = result.get("research_report")
    latest_topic = (
        latest_report.topic.lower()
        if latest_report
        else ""
    )

    print("\nValidation:")
    print_validation(
        "Researcher Called For New Topic",
        "researcher" in handoffs,
    )
    print_validation(
        "Copywriter Not Called",
        "copywriter" not in handoffs,
    )
    print_validation(
        "New Research Report Generated",
        latest_report is not None,
    )
    print_validation(
        "Previous Research Replaced",
        (
            latest_report is not None
            and "cybersecurity" in latest_topic
        ),
    )

    # --------------------------------------------------------
    # Final Summary
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("ALL SCENARIOS COMPLETED")
    print("=" * 70)
