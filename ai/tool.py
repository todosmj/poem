import json
from openai import OpenAI
from dotenv import load_dotenv
import os

def answer(role, prompt, format='json', llm='gpt-4o-mini', output='json'):
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)

    if output.lower() == 'json':
        response = client.chat.completions.create(
            model=llm,
            response_format={"type": "json_object"},  # 1. 순수 JSON 응답 강제
            messages=[
                {
                    'role': 'system',
                    'content': role
                },
                {
                    'role': 'user',
                    'content': prompt + '\n\n출력 형식(json): ' + format
                }
            ],
            n=1,
            max_completion_tokens=2024,
        )
        # 2. 응답 텍스트를 content 변수에 먼저 담은 뒤 정제하여 파싱
        content = response.choices[0].message.content
        content = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(content)
    else:
        response = client.chat.completions.create(
            model=llm,
            messages=[
                {
                    'role': 'system',
                    'content': role
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            n=1,
            max_completion_tokens=2024,
        )
        return response.choices[0].message.content

def remove_empty_lines(text):
    lines = [line for line in text.splitlines() if line.strip()]
    result = '\n'.join(lines)
    return result