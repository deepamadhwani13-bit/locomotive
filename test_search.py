from duckduckgo_search import DDGS
import sys

def test_search():
    results = DDGS().text("What is AI?", max_results=1)
    if results:
        print("ANSWER:", results[0]['body'])
    else:
        print("No results")

if __name__ == "__main__":
    test_search()
