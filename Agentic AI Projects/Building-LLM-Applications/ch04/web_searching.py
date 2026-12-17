
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
from typing import List
import time


def web_search(
    web_query: str,
    num_results: int
) -> List[str]:

    search = DuckDuckGoSearchAPIWrapper(
        region="us-en"
    )

    last_error = None

    for attempt in range(3):
        try:
            results = search.results(
                web_query,
                num_results
            )

            links = [
                r["link"]
                for r in results
                if r.get("link")
            ]

            if links:
                return links

            last_error = Exception("No search results returned")

        except Exception as e:
            last_error = e

        print(f"Search attempt {attempt + 1} failed. Retrying...")
        time.sleep(2)

    raise RuntimeError(
        f"Web search failed after 3 attempts: {last_error}"
    )
