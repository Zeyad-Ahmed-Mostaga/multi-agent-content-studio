
from unittest.mock import patch

from supervisor_multi_agent.agents.copywriter import (
    build_copywriter_graph,
    ReviewFeedback,
)
from supervisor_multi_agent.agents.researcher import (
    ResearchReport,
    ResearchFindings,
)


class MockReviewerLLM:
    def __init__(self, responses):
        self.responses = responses
        self.calls = 0

    def with_structured_output(self, schema, method=None):
        return self

    def invoke(self, messages):
        response = self.responses[self.calls]
        self.calls += 1
        return response


def test_copywriter_revision():

    print("\n" + "=" * 70)
    print("COPYWRITER REVISION TEST")
    print("=" * 70)

    research_report = ResearchReport(
        topic="Impact of Agentic AI on Modern Software Engineering",
        summary=(
            "Agentic AI enables multi-step development workflows, "
            "automates repetitive tasks, and assists software engineers."
        ),
        findings=[
            ResearchFindings(
                finding="Agents can execute multi-step development workflows."
            ),
            ResearchFindings(
                finding="Agents can assist with testing and documentation."
            ),
            ResearchFindings(
                finding="Human oversight remains important for security."
            ),
        ],
        sources=[
            "https://www.langchain.com/blog/agentic-engineering-redefining-software-engineering"
        ],
    )

    instructions = (
        "Write a professional article about Agentic AI "
        "in modern software engineering."
    )

    # Mock reviewer responses
    reviewer_responses = [
        ReviewFeedback(
            feedback=(
                "Add more details about how AI agents assist "
                "with testing and documentation."
            ),
            approved=False,
        ),
        ReviewFeedback(
            feedback="The revised content meets the requirements.",
            approved=True,
        ),
    ]

    mock_reviewer = MockReviewerLLM(reviewer_responses)

    # Patch the reviewer LLM factory, not the graph node
    with patch(
        "supervisor_multi_agent.agents.copywriter.get_copywriter_llm",
        return_value=mock_reviewer,
    ):
        copywriter = build_copywriter_graph()

        result = copywriter.invoke(
            {
                "research_report": research_report,
                "instructions": instructions,
                "revision_count": 0,
            }
        )

    # Display results
    print("\n" + "=" * 70)
    print("COPYWRITER RESULT")
    print("=" * 70)

    print("\nRevision Count:")
    print(result.get("revision_count"))

    print("\nReview Calls:")
    print(mock_reviewer.calls)

    print("\nApproved:")
    print(result.get("approved"))

    print("\nFinal Review Feedback:")
    print(result.get("review_feedback"))

    print("\nFinal Content:")
    print(result.get("final_content"))

    # Validation
    print("\n" + "=" * 70)
    print("VALIDATION")
    print("=" * 70)

    assert mock_reviewer.calls == 2, (
        "Expected exactly two review calls."
    )

    assert result.get("revision_count") == 1
    assert result.get("approved") is True
    assert result.get("final_content")

    print("Initial review rejection: PASSED")
    print("Revision execution: PASSED")
    print("Second review approval: PASSED")
    print("Revision count: PASSED")
    print("Finalization: PASSED")


if __name__ == "__main__":
    test_copywriter_revision()
