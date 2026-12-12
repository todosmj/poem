from openai import OpenAI
from core.config_llm import get_api_key

import streamlit as st

#api key
api_key = get_api_key()
client = OpenAI(api_key=api_key)

#response.crate() 매개변수 생성
common_params = {
    "model": "gpt-5.5",
    "instructions":'당신은 벡터 저장소의 내용을 알려줄 helper야',
    "input": "주인공이 많이 대화한 상대는 누구야?",
    "tools": [{
        "type": "file_search",
        "vector_store_ids": ["vs_6b1cba7dd8148191bf60692195a319cc"]
    }]
}

st.title("운수좋은날")

#대화 히스토리 초기화
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# 답변 생성중 확인
if "generating" not in st.session_state:
    st.session_state.generating = False

#지난 대화 히스토리 출력
for message in st.session_state.chat_history:
    with st.chat_message(message['role']):
        st.write(message['content'])


# 사용자 입력창 (답변생성일때 입력창은 disabled 처리함)
prompt = st.chat_input(
    placeholder=(
        "메세지 입력하세요..."
        if not st.session_state.generating
        else "답변 생성중 ..."
    ),
    disabled=st.session_state.generating,
    key="chat_input"
)

if prompt:
    if not api_key:
        st.error('apikey가 설정되지 않았습니다.')
        st.stop()
    st.session_state.chat_history.append({'role': 'user', 'content': prompt})
    st.session_state.generating= True
    st.rerun()

if st.session_state.generating:
    with st.chat_message('assistant'):
        with st.spinner('waiting'):
            response = client.responses.create(**common_params)
            st.write(response.output_text)
            st.session_state.chat_history.append({'role': 'assistant', 'content': response.output_text})


st.session_state.generating = False
st.rerun()