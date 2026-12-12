from langchain.chat_models import init_chat_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_classic.load import dumps, loads
from langchain_openai import OpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore
import tempfile
import faiss
import os

# PDF를 문서로 변환하는 함수
def pdf_to_document(uploaded_file):
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_filepath = os.path.join(temp_dir, uploaded_file.name)
        with open(temp_filepath, "wb") as f:
            f.write(uploaded_file.getvalue())
        loader = PyPDFLoader(temp_filepath)
        pages = loader.load_and_split()
    return pages

def get_text_splitter(pages):
    text_splittr = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=500,
        chunk_overlap=50
    )
    splits = text_splittr.split_documents(pages)

    return splits
  
# Reciprocal Rank Fusion 함수
def reciprocal_rank_fusion(results: list[list], k=60, top_n=5):
    fused_scores = {}
    for docs in results:
        for rank, doc in enumerate(docs):
            doc_str = dumps(doc)
            if doc_str not in fused_scores:
                fused_scores[doc_str] = 0
            fused_scores[doc_str] += 1 / (rank + k)

    reranked_results = [
        (loads(doc), score)
        for doc, score in sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
    ]

    return reranked_results[:top_n]  

#  Faiss 검색기 수동 설정 함수
def setup_fass_retriever(splits, openai_key):
 
    embeddings_model = OpenAIEmbeddings(openai_api_key=openai_key)
    # 벡터의 크기(차원) 확인 : "hello world"라는 아무 글자나 하나 넣어서 숫자의 개수(차원) 확인
    # 모델마다 크기가 다르기 때문에 필수적으로 확인해야 한다.
    embedding_dimension = len(embeddings_model.embed_query("hello world"))
    # 기본 인덱스: 완전 탐색(Exact Search) 방식
    index = faiss.IndexFlatL2(embedding_dimension)
    
    # -------------------------------------------------------------------------
    # [참고] 대규모 데이터 고속 검색용 ANN(근사 최근접 이웃) 인덱스 교체 시
    # index = faiss.IndexHNSWFlat(embedding_dimension, 32) # 32는 연결 노드 수(정확도-속도 조절)
    # -------------------------------------------------------------------------
    
   # LangChain용 FAISS 객체(VectorStore) 생성
    vectorstore = FAISS(
        embedding_function=embeddings_model, # 문서를 숫자로 바꿀 번역기(임베딩)
        index=index,                         # 숫자를 저장하고 검색할 FAISS 인덱스
        docstore=InMemoryDocstore(),         # 실제 '텍스트 원본'을 저장할 파이썬 메모리 공간
        index_to_docstore_id={}              # FAISS의 숫자 ID와 원본 텍스트의 ID를 연결해 줄 장부(딕셔너리)
    )
    # 임베딩 숫자(벡터)  FAISS 인덱스에 저장, 
    # 텍스트 원본 메모리(docstore)에 저장, 0부터 시작하는 고유 번호(ids)를 생성(메모리에 저장)
    vectorstore.add_documents(documents=splits, ids=range(len(splits)))
    
    #
    faiss_retriever = vectorstore.as_retriever()

    return faiss_retriever


#  다중 쿼리 생성기
def setup_multiquery(model_choice, openai_key):
    template = """
    당신은 AI 언어 모델 조수입니다. 주어진 사용자 질문에 대해 벡터 데이터베이스에서 관련 문서를 검색할 수 있도록 
    다섯 가지 다른 버전을 생성하는 것입니다. 
    사용자 질문에 대한 여러 관점을 생성함으로써, 거리 기반 유사성 검색의 한계를 극복하는 데 도움을 주는 것이 목표입니다. 
    각 질문은 새 줄로 구분하여 제공하세요. 원본 질문: {question}
    """
    prompt_perspectives = ChatPromptTemplate.from_template(template)

    # 다중 쿼리 생성기
    generate_queries = (
        prompt_perspectives
        | init_chat_model(model=model_choice, openai_api_key=openai_key)
        | StrOutputParser()
        | (lambda x: x.split("\n"))
    )

    
    return generate_queries 


# 최종 체인 조립 함수 (메인 실행 함수)
def setup_final_reg_chain(retrieval_chain_rag_fusion, model_choice, openai_key):   
    # 최종 프롬프트 및 LLM 설정
    template = """다음 맥락을 바탕으로 질문에 답변하세요:

    {context}

    질문: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)
    llm = init_chat_model(model=model_choice, openai_api_key=openai_key)

    # 최종 RAG 체인 반환
    final_rag_chain = (
        {"context": retrieval_chain_rag_fusion, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return final_rag_chain



   