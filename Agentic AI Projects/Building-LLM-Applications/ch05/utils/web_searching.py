
import os
from typing import List

from dotenv import load_dotenv
from langchain_tavily import TavilySearch


# Load API keys from the project .env file
load_dotenv()


def web_search(web_query: str, num_results: int = 5) -> List[str]:
    """
    Search the web using Tavily and return relevant result URLs.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        print("ERROR: TAVILY_API_KEY is missing from the .env file.")
        return []

    try:
        search_tool = TavilySearch(
            max_results=num_results,
            topic="general",
            search_depth="advanced",
            include_answer=False,
            include_raw_content=False
        )

        print(f"Searching Tavily for: {web_query}")

        response = search_tool.invoke({
            "query": web_query
        })

        results = response.get("results", [])

        urls = []

        for result in results:
            url = result.get("url")

            if url and url not in urls:
                urls.append(url)

                print(
                    f"Found: {result.get('title', 'Untitled')} | {url}"
                )

        if not urls:
            print(f"No relevant results found for: {web_query}")

        return urls

    except Exception as error:
        print(f"Tavily search failed: {error}")
        return []
