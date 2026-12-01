import os

from langchain.tools import tool
from langchain_tavily import TavilySearch, TavilyExtract

from supervisor_multi_agent.config.settings import get_settings

from pydantic import BaseModel, Field

settings = get_settings()

os.environ["TAVILY_API_KEY"] = settings.TAVILY_API_KEY.get_secret_value()

search_client = TavilySearch(
    max_results=3,
    topic='general',
    search_depth='basic',
)


extract_client = TavilyExtract(
    extract_depth="basic",
    format="markdown",
)


######################### create scemas for the tool inputs ##################################

class SearchInput(BaseModel):
    query: str = Field(
        min_length=3,
        max_length=500,
        description="A clear and specific search query.",
    )


class ExtractInput(BaseModel):
    urls: list[str] = Field(
        min_length=1,
        max_length=3,
        description="List of 1 to 3 webpage URLs to extract content from.",
    )


#################################### Create Tools ########################################

@tool(args_schema=SearchInput)
def search_web(query: str)-> dict:
        """Search the web and return relevant sources.

        Args:
            query: A clear, specific search query.

        Returns:
            Relevant sources, including each source's title, URL,
            content preview, and relevance score.
        """
        
        response = search_client.invoke({'query': query})
        results = []
        for result in response.get('results', []):
            results.append({
                    'title': result.get('title'),
                    'url': result.get('url'),
                    "content": (result.get("content") or "")[:1000],
                    'score': result.get('score')
            })
        return {
            'query': query,
            'total_results': len(results),
            'results': results
        }
            




@tool(args_schema=ExtractInput)
def extract_webpages(urls: list[str]) -> dict:
    """Extract webpage content from a list of URLs.

    Returns the extracted Markdown content and metadata
    for each successfully extracted webpage.
    """

    response = extract_client.invoke({
        "urls": urls,
    })

    results = []

    for item in response.get("results", []):
        content = item.get("raw_content") or ""

        results.append({
            "url": item.get("url"),
            "content": content[:4000],
            "content_truncated": len(content) > 4000,
        })

    return {
        "total_extracted": len(results),
        "results": results,
        "failed_results": response.get("failed_results", []),
    }



research_tools = [
    search_web,
    extract_webpages,
]

