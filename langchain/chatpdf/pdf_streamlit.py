# 배포시 에는 Chroma 대신 sqlite3를 사용하도록 함
try:
    __import__("pysqlite3")
    import sys

    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass


import streamlit as st
import tempfile
import os

from core.config_llm import connectModelWithKey
from langchain.chat_models import init_chat_model
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.retrievers import MultiQueryRetriever
from langchain_core.runnables import RunnablePassthrough
from langsmith import Client
from langchain_core.output_parsers import StrOutputParser



from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from langchain_classic.callbacks.base import BaseCallbackHandler



class StreamHandler(BaseCallbackHandler):
    def __init__(self, container, initial_text=""):
        self.container = container
        self.text=initial_text
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.text+=token
        self.container.markdown(self.text)

#pdf를 업로드 후 임시폴더 저장하고 PAGES형태로 리턴
def pdf_to_document(uploaded_file):
  temp_dir = tempfile.TemporaryDirectory() # 임시폴더 생성
  temp_filepath = os.path.join(temp_dir.name, uploaded_file.name)
  with open(temp_filepath, "wb") as f:
      f.write(uploaded_file.getvalue())
      
  loader = PyPDFLoader(temp_filepath)#임시폴더에서 업로드된 pdf로딩
  pages = loader.load_and_split()
  return pages


api_key = st.text_input("KEY입력", type="password")
st.title("Chat PDF 😀")
st.write("---")

if not api_key:
    st.warning("OpenAI API 키를 입력해 주세요.")
    st.stop()

uploaded_file = st.file_uploader('PDF 파일 업로드', type=["pdf"])
if uploaded_file is not None:
  pages = pdf_to_document(uploaded_file)
  # print(pages[0])

  #텍스트 분할(청킹: llm 이 한번에 처리할 수 있는 크기로 나눈거)
  text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100, #각 청크의 최대 길이
    chunk_overlap=20, #인접한 청크사이의 중복영역, 문장이 끊기는 문제 해결 20글자 겹침 (청크 사이즈 의 10%정도로 가져옴)
    length_function=len, #청크길이 측정하는 함수
    is_separator_regex=False, #단순한 문자열로 해석
  )

  texts = text_splitter.split_documents(pages)


  #임베딩
  embeddings = OpenAIEmbeddings(
    model= "text-embedding-3-large",
    api_key= api_key
  )

  # 백터디비 생성
  db = Chroma.from_documents(texts, embeddings)

  # 캐싱 문제 발생시 아래 코드를 2줄을 주석해제 하여서 사용
  import chromadb
  chromadb.api.client.SharedSystemClient.clear_system_cache()


  #입력창
  st.header("PDF에게 질문하세요.")
  question = st.text_input("질문하세요")
  llm = connectModelWithKey(api_key)


  #검색 결과 format
  def format_docs(docs):
    return '\n\n'.join(doc.page_content for doc in docs)

  #질문 증강
  def augmented_question():
    # multi query는 기본적으로 4개 생성한다
    retriever_form_llm = MultiQueryRetriever.from_llm(
      retriever=db.as_retriever(), llm=llm
    )

    return retriever_form_llm


  if st.button("질문하기"):
    with st.spinner('Wait for it...'):
        #검색기능
        # multi query는 기본적으로 4개 생성한다
        retriever_form_llm = augmented_question()

        # 6. 답변 생성 (Generate)
        client = Client()
        prompt = client.pull_prompt('rlm/rag-prompt',dangerously_pull_public_prompt=True) #dangerously_pull_public_prompt는 보안에 막히는이 없도록 허용

        chat_box = st.empty()
        stream_handler = StreamHandler(chat_box)
        generate_llm = init_chat_model(model="gpt-5.5", openai_api_key=api_key, streaming=True, callbacks=[stream_handler])


        #체인
        rag_chain = (
          {'context': retriever_form_llm | format_docs, 'question': RunnablePassthrough()} #실행시 입력값(질문)을 그대로 사용
          | prompt
          | generate_llm
          | StrOutputParser()
        )

        result = rag_chain.invoke(question)

        #strem 사용시 불필요
        # st.write(result)
