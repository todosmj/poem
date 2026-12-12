import os
from langchain.chat_models import init_chat_model

try:
  from dotenv import load_dotenv
except ImportError:
  load_dotenv = None


def get_api_key():
  if load_dotenv is not None:
    load_dotenv()
  return os.getenv("OPENAI_API_KEY")


def connectModel():
  model = init_chat_model(
      "gpt-5.5",
      timeout=120,
      max_completion_tokens=1000,
      max_retries=1,
      api_key=get_api_key(),
  )
  return model


def connectModelWithKey(api_key):
  model = init_chat_model(
      "gpt-5.5",
      timeout=120,
      max_completion_tokens=1000,
      max_retries=1,
      api_key=api_key,
  )
  return model