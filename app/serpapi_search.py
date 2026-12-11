import os, sys, time
import serpapi
from dotenv import load_dotenv

load_dotenv()
if not os.environ.get("SERPAPI_API_KEY"):
    sys.exit("SERPAPI_API_KEY isn't set. Copy .env.example to .env in the repository root and add your SerpApi key.")
serpapi_client = serpapi.Client(api_key=os.environ["SERPAPI_API_KEY"], timeout=60)

# Only the top 5 results, with the fields Qwen needs. Google says "Fully empty" in organic_results_state (Google News:
# news_results_state) when it found nothing (status is still Success); error carries SerpApi's message.
RESTRICTORS = {
    "google": "search_information.organic_results_state,answer_box,organic_results[0:5].{title,link,snippet,date},error",
    "google_news": "search_information.news_results_state,news_results[0:5].{title,link,source.name,date},error",
    "baidu": "answer_box,organic_results[0:5].{title,link,snippet},error",
    "naver": "web_results[0:5].{title,link,snippet},error",
}

def serpapi_search(engine, query, recency=None):
    params = {"engine": engine, "query" if engine == "naver" else "q": query,
              "json_restrictor": RESTRICTORS[engine], "output": "md"}
    if recency and engine == "google":  # Google's time filter: qdr:d, qdr:w, qdr:m or qdr:y
        params["tbs"] = "qdr:" + recency[0]
    start = time.time()
    results = serpapi_client.search(params)
    return {"engine": engine, "format": "markdown", "text": results, "seconds": round(time.time() - start, 2)}
