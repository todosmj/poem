from core.config_llm import connectModel
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser;

#model 생성
model = connectModel()


#프롬프트 템플릿 사용
prompt = PromptTemplate.from_template(
  """
    이 음식의 '{review}'에 대해 '{score1}'점 부터 '{score2}'까지 평가해 주세요
  """
)

#아웃 파서 사용
#체인 연결 후 실행
chain = prompt | model | StrOutputParser()


try:
  response = chain.invoke({
    "review" : "맛 있었는데 배달 포장이 터져있어서 아쉬웠다",
    "score1": "1",
    "score2": "5"
  })
  print(f"평가 결과 : {response}")

except Exception as e:
  print(f"Error: {e}")