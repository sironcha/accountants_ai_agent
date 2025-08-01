from openai import OpenAI
from agent_config import AgentConfig

client = OpenAI(api_key=AgentConfig.OPENAI_API_KEY)

PROMPT_TEMPLATE = """
You are a highly intelligent and reliable financial assistant. Analyze the document and answer the query clearly.

Document:
{document}

Query:
{query}

Answer:
"""

async def get_answer(document: str, query: str) -> str:
    prompt = PROMPT_TEMPLATE.format(document=document[:3000], query=query)
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error: {str(e)}"
