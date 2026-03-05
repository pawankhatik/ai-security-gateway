import os
import requests
from openai import OpenAI
import anthropic

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
CLAUDE_KEY = os.getenv("CLAUDE_API_KEY")
PERPLEXITY_KEY = os.getenv("PERPLEXITY_API_KEY")

openai_client = OpenAI(api_key=OPENAI_KEY)
claude_client = anthropic.Anthropic(api_key=CLAUDE_KEY)


def ask_openai(prompt):

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


def ask_claude(prompt):

    message = claude_client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text


def ask_perplexity(prompt):

    url = "https://api.perplexity.ai/chat/completions"

    headers = {
        "Authorization": f"Bearer {PERPLEXITY_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "sonar-small-online",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    r = requests.post(url, json=payload, headers=headers)

    return r.json()["choices"][0]["message"]["content"]


def route_to_llm(prompt, provider):

    if provider == "ChatGPT":
        return ask_openai(prompt)

    if provider == "Claude":
        return ask_claude(prompt)

    if provider == "Perplexity":
        return ask_perplexity(prompt)

    return "Unknown provider"