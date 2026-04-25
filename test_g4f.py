import g4f
from g4f.client import Client

try:
    client = Client(provider=g4f.Provider.BlackboxPro)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Explain AI briefly."}],
    )
    print("SUCCESS:", response.choices[0].message.content)
except Exception as e:
    print("ERROR:", e)
