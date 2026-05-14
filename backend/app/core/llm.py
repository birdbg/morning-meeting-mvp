from app.core.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

def call_llm(prompt: str) -> str:
    if not LLM_API_KEY:
        return ''
    try:
        from openai import OpenAI
        client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        resp = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {'role': 'system', 'content': '你是制造管控中心智能早会助手，输出正式、简洁、可播报的中文。'},
                {'role': 'user', 'content': prompt},
            ],
            temperature=0.3,
        )
        return resp.choices[0].message.content or ''
    except Exception as e:
        print('LLM 调用失败，转本地规则生成：', e)
        return ''
