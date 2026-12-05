import streamlit as st
from core.config_llm import connectModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


model = connectModel()

#prompt
def call_llm(title):
   prompt = ChatPromptTemplate.from_messages([
      ("system", "너는 시인이야."),
      ("human", "{title}에 대한 시를 써줘.")
   ])
   chain = prompt | model | StrOutputParser()
   response = chain.invoke({"title": title})
   return response;


#ui
st.title("_AI 시인_ :sunglasses:")
title = st.text_input("시의 주제를 입력하세요", "비")
st.write("시의 주제:", title)

if st.button("시 작성"):

  with st.spinner("Wait for it...", show_time=True):
      response = call_llm(title)
      st.write(response)
  st.success("Done!")
  