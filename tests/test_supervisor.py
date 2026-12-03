
from langchain_core.messages import HumanMessage

from supervisor_multi_agent.agents.supervisor import (
    build_supervisor_agent,
)


if __name__ == "__main__":

    supervisor_agent = build_supervisor_agent()

    config = {
        "configurable": {
            "thread_id": "supervisor_test_01"
        },
        "recursion_limit": 50,
    }

    result = supervisor_agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "Research the impact of Agentic AI on modern "
                        "software engineering, then write a well-structured "
                        "article based on your research."
                    )
                )
            ]
        },
        config=config,
    )

    print("\n" + "=" * 60)
    print("SUPERVISOR TEST RESULTS")
    print("=" * 60)

    print("\nResearch Report:")
    report = result.get("research_report")

    if report:
        print(f"Topic: {report.topic}")
        print(f"Findings: {len(report.findings)}")
    else:
        print("No research report generated.")

    print("\nFinal Content:")
    print(result.get("final_content"))

    print("\nLast Message:")
    print(result["messages"][-1].content)
