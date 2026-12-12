import streamlit as st
import llama_fn as fn
st.set_page_config(
    page_title="이메일 생성기", #브라우저 상단 탭에 표시
    page_icon='📮', # 브라우저 탭 제목 옆에 표시되는 이모지
    layout='centered', #가운데로 모아 좁은 폭으로 정렬
)
with st.sidebar:
  st.title("⚒ 스타일 설정")
  select_tone = st.selectbox("이메일 말투",["부드러운/친근한","비즈니스 격식체","캐주얼","단호한/공식적인"])
  select_len = st.sidebar.radio("본문길이",['간결하게',"기본","상세하게"])

st.header("이메일 생성기 📮 ")
language = st.selectbox(
  "이메일 작성 언어를 선택하세요",
  ["영어", "일본어", "한국어", "프랑스어"]
)
form_input = st.text_area('이메일 주제를 입력하세요',height=100)

col1, col2 = st.columns([10,10])
with col1:
  email_sender = st.text_input('보내는 사람 이름')
with col2:
  email_recipient = st.text_input('받는 사람 이름')

submit = st.button('생성하기!')
if submit:
  with st.spinner("Wait for it..."):
    response = fn.getLLMResponse(
      form_input,
      email_sender,
      email_recipient,
      language,
      select_tone,
      select_len
    )
    st.write(response)
    

