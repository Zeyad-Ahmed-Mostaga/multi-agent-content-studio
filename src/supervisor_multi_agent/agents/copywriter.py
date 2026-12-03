from typing_extensions import TypedDict, NotRequired , Literal
from pydantic import BaseModel , Field
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from supervisor_multi_agent.agents.researcher import ResearchReport , ResearchFindings
from supervisor_multi_agent.prompts.copywriter import COPYWRITER_SYSTEM_PROMPT , CONTENT_REVIEW_PROMPT

from supervisor_multi_agent.config.llm import get_copywriter_llm

from langgraph.graph import StateGraph,START,END

MAX_REVISIONS = 1


# Scemas 
# Graph State
class CopywriterState(TypedDict):
    # Inputs from the Parent Graph
    research_report: ResearchReport
    instructions: NotRequired[str]

    # Internal Workflow State
    draft_content: NotRequired[str]
    review_feedback: NotRequired[str]
    approved: NotRequired[bool]
    revision_count: NotRequired[int]
    final_content: NotRequired[str]

# Review Scema 
class ReviewFeedback(BaseModel):
    feedback: str = Field(
        description="Constructive feedback provided by the reviewer for the draft content."
    )
    approved: bool = Field(
        description="Indicates whether the draft content has been approved or requires revisions."
    )


# nodes 

generate_llm = get_copywriter_llm()
# node to genereate content from research report and instructions
def generate_content(state:CopywriterState)->dict:
    previous_draft = state.get("draft_content",'')
    review_feedback = state.get("review_feedback",'')
    is_revision = bool(previous_draft and review_feedback)

    revision_count = state.get("revision_count", 0)

    if is_revision:
        revision_count += 1

    research_report = state["research_report"]
    instructions = state.get("instructions", "Write a comprehensive and well-structured article based on the research.")
    
    revision_context =''
    if previous_draft and review_feedback:
        revision_context = f"##Previous Draft:\n{previous_draft}\n\n##Review Feedback:\n{review_feedback}\n\n"

    messages = [
        {"role": "system", "content": COPYWRITER_SYSTEM_PROMPT},
        {"role": "user", "content": f"##Research Report:\n{research_report.model_dump_json()}\n\n##Instructions:\n{instructions}\n\n##Revision Context:\n{revision_context}"}
       
        ]
    
    result = generate_llm.invoke(messages)
    return {
        "draft_content": result.content,
        'revision_count': revision_count
        
        }

# Review node to evaluate the generated content against the research report and instructions
def review_content(state:CopywriterState)->dict:
    reviewr_llm = get_copywriter_llm().with_structured_output(schema=ReviewFeedback,method="json_schema",strict=True)
    draft_content = state.get('draft_content','')
    instructions = state.get("instructions", "Write a comprehensive and well-structured article based on the research.")
    research_report = state["research_report"]
    messages = [
        SystemMessage(content=CONTENT_REVIEW_PROMPT),
        HumanMessage(content=f"##Draft Content:\n{draft_content}\n\n##Research Report:\n{research_report.model_dump_json()}\n\n##Instructions:\n{instructions}")
    ]
    result = reviewr_llm.invoke(messages)
    feedback = result.feedback
    approved = result.approved

    return {"review_feedback": feedback, "approved": approved}

#Finalize node 
def finalize_content(state:CopywriterState)->dict:
    #if state.get("approved", False):
        #final_content = state['draft_content']
    final_content = state.get("draft_content", "")
    return {"final_content": final_content}    


# Routing Function 
def route_after_review(
    state: CopywriterState,
) -> Literal["finalize_content", "generate_content"]:
    approved = state.get("approved", False)
    revision_count = state.get("revision_count", 0)
    if approved:
        return "finalize_content"
    if revision_count < MAX_REVISIONS:
        return "generate_content"
    return "finalize_content"
    

# Buikd the graph 
def build_copywriter_graph() -> StateGraph:
    builder = StateGraph(CopywriterState)

    #nodes 
    builder.add_node(generate_content , 'generate_content')
    builder.add_node(review_content , 'review_content')
    builder.add_node(finalize_content , 'finalize_content')

    #Edges 
    builder.add_edge(START,'generate_content')
    builder.add_edge('generate_content','review_content')
    builder.add_conditional_edges(
                "review_content",
                route_after_review,
                ["finalize_content", "generate_content"],
)
    builder.add_edge('finalize_content',END)
    return builder.compile()






