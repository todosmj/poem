from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever

import streamlit as st
import hybrid_fn as hf

st.title("_ChatPDF Hybrid Serach_ 🔍")
st.write("---")
st.write("PDF 파일을 업로드하고 내용을 기반으로 질문하세요 📕")
api_key = st.text_input('OPENAI_API_KEY', type='password')

option = st.selectbox(
    "사용할 GPT 모델을 선택하세요",
    ("gpt-5.5", "gpt-6-astra", "gpt-5-mini"),
)

uploaded_file = st.file_uploader("PDF 파일을 업로드해주세요!!",type='pdf')
if uploaded_file is not None:
    # api 키 확인
    if not api_key:
        st.write('API KEY 입력하세요')
        st.stop()

    # 업로드 및 pdf 로딩
    pages = hf.pdf_to_document(uploaded_file)

    # pdf 분할
    splits = hf.get_text_splitter(pages)

    # faiss 리트리버
    faiss_retriver = hf.setup_fass_retriever(splits, api_key)

    # BM25 리트리버
    bm25_retriver = BM25Retriever.from_documents(splits)
    bm25_retriver.k = 2

    #앙상블 리트리버
    ensemble_retriver = EnsembleRetriever(
        retrievers=[bm25_retriver, faiss_retriver],
        weights=[0.2, 0.8]
    )

    #다중쿼리 생성
    generate_queries = hf.setup_multiquery(option, api_key)
    retriver_chain = generate_queries | ensemble_retriver.map() | hf.reciprocal_rank_fusion

    #최종 rag체인 생성
    final_chain = hf.setup_final_reg_chain(retriver_chain, option, api_key)

    st.write('------')
    st.header('PDF에 질문하세요')
    question = st.text_input('질문을 입력하세요')
    if st.button('질문하기'):
        with st.spinner('답변 생성 중....'):
            result = final_chain.invoke(question)
            
            st.write('결과출력')
            st.write(result)