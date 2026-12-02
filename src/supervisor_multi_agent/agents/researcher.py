from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelRetryMiddleware,
    ToolRetryMiddleware,
    ToolCallLimitMiddleware,
    ModelCallLimitMiddleware,
)
from langchain.agents.structured_output import ToolStrategy

from pprint import pprint
from pydantic import BaseModel, Field

from supervisor_multi_agent.prompts.researcher import RESEARCHER_SYSTEM_PROMPT
from supervisor_multi_agent.tools.research_tools import research_tools
from supervisor_multi_agent.config.llm import get_researcher_llm

class ResearchFindings(BaseModel):
    finding: str = Field(
        description="A key finding discovered during the research."
    )
    sources: list[str] = Field(
        description="List of source URLs that support the finding."
    )

class ResearchReport(BaseModel):
    topic:str = Field(
        description="The main topic or research question being investigated."
    )   
    summary: str = Field(
        description="A concise summary of the research findings."
    )
    findings: list[ResearchFindings] = Field(
        description="A list of key findings, each with supporting sources."
    )

def build_researcher_agent():
    return create_agent(
        name="Researcher",
        system_prompt=RESEARCHER_SYSTEM_PROMPT,
        model= get_researcher_llm(),
        tools = research_tools,
        response_format=ToolStrategy(
            schema=ResearchReport,
            handle_errors=False,
        ),
        middleware=[
            ModelRetryMiddleware(max_retries=3),
            ToolRetryMiddleware(
                                 max_retries=3,
                                on_failure=lambda exc: (
                                "Tool execution failed after retry attempts. "
                                f"Error type: {type(exc).__name__}. "
                                "Try a different query or continue with available sources."),
                                 ),
            ToolCallLimitMiddleware(
                                    tool_name="search_web",
                                    run_limit=2,
                                    exit_behavior="continue",
                                ),

            ToolCallLimitMiddleware(
                                        tool_name="extract_webpages",
                                        run_limit=2,
                                        exit_behavior="continue",
                                    ),

            ToolCallLimitMiddleware(
                                        run_limit=5,
                                        exit_behavior="end",
                                    ),

            ModelCallLimitMiddleware(
                                     run_limit=12,
                                     exit_behavior="end"
                                     ),
        ],
    )

