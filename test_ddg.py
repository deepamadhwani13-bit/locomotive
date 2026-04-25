from duckduckgo_search import DDGS
import sys

def test_chat():
    try:
        # DDGS chat uses gpt-4o-mini, claude-3-haiku, llama-3.1-70b, or mixtral-8x7b
        response = DDGS().chat("Explain what AI is in one simple sentence.", model="gpt-4o-mini")
        print("SUCCESS:", response)
    except Exception as e:
        print("ERROR:", e)

if __name__ == "__main__":
    test_chat()
