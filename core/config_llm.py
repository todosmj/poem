from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model



def get_api_key():
  load_dotenv()
  return os.getenv("OPENAI_API_KEY")

def connectModel():
  model = init_chat_model(
    "gpt-5.5",
    # Kwargs passed to the model:
    #temperature=0.7,
    timeout=120,
    #max_tokens=1000,
    max_completion_tokens=1000, #생성 최대 토큰 수
    max_retries=1,  # 재시도 횟수
    api_key = get_api_key()
  )

  return model;

def connectModelWithKey(api_key):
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

    return model