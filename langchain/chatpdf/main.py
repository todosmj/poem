from core.config_llm import get_api_key, connectModel

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_classic.retrievers.multi_query import MultiQueryRetriever
from langsmith import Client
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


#1 PDF Load : pdf 로딩 및 페이지별로 나누기
loader = PyPDFLoader('현진건-운수_좋은_날+B3356-개벽.pdf')
pages = loader.load_and_split()
# print(pages[6])

#2. Split : 텍스트 분할(청킹: llm이 한번에 처리할 수 있는 크기로 나눈거)
text_splitter = RecursiveCharacterTextSplitter(
  chunk_size=100, #각 청크의 최대 길이
  chunk_overlap=20, #인접한 청크사이의 중복영역, 문장이 끊기는 문제 해결 20글자 겹침 (청크 사이즈 의 10%정도로 가져옴)
  length_function=len, #청크길이 측정하는 함수
  is_separator_regex=False, #단순한 문자열로 해석
)

texts = text_splitter.split_documents(pages)
#print(texts[0])
#print(texts[1])


#3. Embbedding
api_key = get_api_key()

# 임베딩 객체 생성
embedding_model = OpenAIEmbeddings(
  model='text-embedding-3-large',
  api_key=api_key
)


#4. VectorDB: 벡터화, 저장
db = Chroma.from_documents(texts, embedding_model)


# 5. 검색
#검색기 생성
llm = connectModel();
# multi query는 기본적으로 4개 생성한다
retriever_form_llm = MultiQueryRetriever.from_llm(
  retriever=db.as_retriever(), llm=llm
)

question = "이 소설의 주인공이 하루 동안 느낀 감정의 변화를 알려줘"
#docs = retriever_form_llm.invoke(question)
#print(len(docs)) #몇개의 검색결과가 나왔는지 확인
#print(docs)

# 6. 답변 생성 (Generate)
client = Client()
prompt = client.pull_prompt('rlm/rag-prompt',dangerously_pull_public_prompt=True) #dangerously_pull_public_prompt는 보안에 막히는이 없도록 허용

#검색 결과 format
def format_docs(docs):
  return '\n\n'.join(doc.page_content for doc in docs)

#체인
rag_chain = (
  {'context': retriever_form_llm | format_docs, 'question': RunnablePassthrough()} #실행시 입력값(질문)을 그대로 사용
  | prompt
  | llm
  | StrOutputParser()
)

result = rag_chain.invoke(question)
print(result)