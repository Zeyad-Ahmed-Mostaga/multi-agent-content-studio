from langgraph.graph import MessagesState
from langchain_core.messages import AnyMessage
from langgraph.prebuilt import ToolNode
from langgraph.graph import START , END ,StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import tools_condition
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage,AIMessage,SystemMessage


from supervisor_multi_agent.agents.researcher import ResearchReport , ResearchFindings , build_researcher_agent 
from supervisor_multi_agent.agents.copywriter import build_copywriter_graph 
from supervisor_multi_agent.config.llm import get_supervisor_llm
from supervisor_multi_agent.prompts.supervisor import SUPERVISOR_SYSTEM_PROMPT

from typing import Literal ,Annotated ,NotRequired

from langchain_core.tools import tool, InjectedToolCallId
from langchain_core.messages import ToolMessage
from langgraph.types import Command


research_agent =build_researcher_agent()
copywriter_agent = build_copywriter_graph()
checkpointer = InMemorySaver(
    serde=JsonPlusSerializer(
        allowed_msgpack_modules=[
            ResearchReport,
            ResearchFindings,
        ]
    )
)
class SupervisorState(MessagesState):
    task_description:NotRequired[str]
    research_report: NotRequired[ResearchReport | None]
    final_content: NotRequired[str | None]    




@tool
def handoff_to_subagent(
    agent_name: Literal["researcher", "copywriter"],
    task_description: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """
    Delegate a specialized task to the appropriate subagent.

    Available agents:

    - researcher:
      Use for researching a topic, investigating questions,
      gathering information from reliable sources, and producing
      a structured ResearchReport.

    - copywriter:
      Use for writing articles, blog posts, reports, and other
      substantial content. The Copywriter requires a ResearchReport
      and the user's original writing instructions.

    Args:
        agent_name:
            The target subagent. Must be either "researcher"
            or "copywriter".

        task_description:
            A clear, self-contained description of the task.
            Include the user's objective, relevant context,
            constraints, and expected output.

            For the researcher, describe what needs to be investigated.

            For the copywriter, include the writing requirements,
            desired format and style, and instructions to use
            the available ResearchReport.

    Returns:
        Command:
            Transfers control to the selected subagent and updates
            the shared workflow state with the task description.

    Important:
        Writing requests must always be delegated to the Researcher
        first, then to the Copywriter after research is completed.
    """
    update = {
        "task_description": task_description,
        "messages": [
            ToolMessage(
                name=f"handoff_to_{agent_name}",
                content=f"Successfully handed off task to {agent_name}.",
                tool_call_id=tool_call_id,
            )
        ],
    }

    # Clear previous workflow results when starting new research
    if agent_name == "researcher":
        update["research_report"] = None
        update["final_content"] = None

    return Command(
        goto=f"call_{agent_name}",
        update=update,
    )
tools = [handoff_to_subagent]
llm = get_supervisor_llm()
llm_with_tools = llm.bind_tools(tools)

def supervisor(state: SupervisorState) -> dict:
    messages = [
        SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT),
        *state["messages"],
    ]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}




def call_researcher(
    state: SupervisorState,
    config: RunnableConfig,
) -> dict:

    research_response = research_agent.invoke(
        {
            "messages": [
                HumanMessage(content=state["task_description"])
            ]
        },
        config=config,
    )

    research_report = research_response.get("structured_response")

    if research_report is None:
        raise ValueError(
            "Researcher did not return a valid ResearchReport."
        )

    return {
        "research_report": research_report,
        "messages": [
            AIMessage(
                name="researcher",
                content=(
                    "Research completed successfully.\n\n"
                    f"{research_report.model_dump_json()}\n\n"
                    "IMPORTANT: Check the original user request. "
                    "If the user requested an article, blog post, "
                    "or other written content, you MUST now call "
                    "handoff_to_subagent with agent_name='copywriter'. "
                    "The Copywriter must use this ResearchReport "
                    "and the user's original instructions."
                ),
            )
        ],
    }


""""
def call_researcher(
    state: SupervisorState,
    config: RunnableConfig,
) -> dict:

    research_response = research_agent.invoke(
        {
            "messages": [
                HumanMessage(content=state["task_description"])
            ]
        },
        config=config,
    )

    print("\n" + "=" * 60)
    print("RESEARCHER DEBUG")
    print("=" * 60)

    print("Response Keys:", research_response.keys())
    print(
        "Structured Response:",
        research_response.get("structured_response"),
    )

    if research_response.get("structured_response") is None:
        print("\nLast Researcher Message:")
        print(research_response["messages"][-1].content)

        raise ValueError(
            "Researcher did not return a valid ResearchReport."
        )

    research_report = research_response["structured_response"]

    return {
        "research_report": research_report,
        "messages": [
            AIMessage(
                name="researcher",
                content=(
                    "Research completed successfully.\n\n"
                    f"{research_report.model_dump_json()}"
                ),
            )
        ],
    }
"""
def call_copywriter(state:SupervisorState,config:RunnableConfig)->dict:
    research_report = state.get("research_report")

    if research_report is None:
        raise ValueError(
            "Cannot call copywriter without a research report."
        )    
    copywriter_response = copywriter_agent.invoke(
        {
            'research_report':state['research_report'],
            'instructions': state['task_description'],
            "revision_count": 0,

        },
        config=config
    )
    final_content = copywriter_response['final_content']
    return{
        'final_content':final_content,
        'messages':[
            AIMessage(
                name="copywriter",
                content=(
                    final_content
                    if final_content
                    else "Copywriter could not produce approved content."
                ),
            )]
    }

def build_supervisor_agent():
    builder = StateGraph(SupervisorState)

    builder.add_node("supervisor", supervisor)
    builder.add_node(
    "tools",
    ToolNode(tools),
    destinations=("call_researcher", "call_copywriter"),
)
    builder.add_node("call_researcher", call_researcher)
    builder.add_node("call_copywriter", call_copywriter)

    builder.add_edge(START, "supervisor")

    builder.add_conditional_edges(
        "supervisor",
        tools_condition,
    )

    builder.add_edge("call_researcher", "supervisor")
    # builder.add_edge("call_copywriter", "supervisor")
    builder.add_edge("call_copywriter", END)
    return builder.compile(checkpointer=checkpointer)



