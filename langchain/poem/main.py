from core.config_llm import get_api_key
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

#환경 공통 function - pyproject.toml 에 경로 설정
api_key = get_api_key()

model = init_chat_model(
    "gpt-5.5",
    # Kwargs passed to the model:
    #temperature=0.7,
    timeout=120,
    #max_tokens=1000,
    max_completion_tokens=1000, #생성 최대 토큰 수
    max_retries=1,  # 재시도 횟수
    api_key = api_key
)

#response = model.invoke('안녕하세요.')
#print(response.content)

prompt = ChatPromptTemplate.from_messages([
  ('system', "당신은 친절하고 유용한 AI 어시스턴트입니다"),
  ('user', "{input}")
])

#문자열 출력 파서
output_parser = StrOutputParser()

#LLM 체인 구성
chain = prompt | model | output_parser

title = "비"
result = chain.invoke({'input':'{title}를 주제로한 시를 작성해'})
print(result)

