
import streamlit as st
import tools_yfinace as t
from core.config_llm import connectModel

#model 생성
model = connectModel()

# tool 바인딩
model_tools = model.bind_tools(t.tools)

st.title("📈 실시간 주식 분석 chatbot 💬")

# 맥락유지를 위해 messages 초기 생성
if "messages" not in st.session_state:
  st.session_state.messages = [{"role":"system","content":'너는 주식 전문 상담사야'}]

# 답변 생성 중인지 여부를 저장하는 상태 플래그 (기본값: False)
if "generating" not in st.session_state:
    st.session_state["generating"] = False

# 기존 내용 출력
for msg in st.session_state.messages:
  if msg['role'] in ['user','assistant']:
    # 내용이 존재하고, 공백을 제거했을때도 빈 문자열이 아닌경우
    if msg.get('content') and msg['content'].strip():
      st.chat_message(msg['role']).write(msg['content'])

# 입력창편집,안내 문구(placeholder)도 동적으로 변경, 
# 조건부 표현식(A if 조건 else B)을 한 줄로 인라인 작성
prompt = st.chat_input(
    placeholder="메시지를 입력하세요..."
    if not st.session_state.generating
    else "답변을 생성하는 중입니다...",
    disabled=st.session_state.generating,
    key="chat_input",# 동일한 위젯으로 인식시켜 rerun 시 입력창이 2개로 겹치는 버그 방지
)

#사용자 입력 및 결과 
if prompt:
  # 사용자가 입력한 메시지를 대화 기록에 추가
  st.session_state.messages.append({'role':'user','content':prompt})
  # 상태를 '생성 중(True)'으로 변경
  st.session_state.generating = True
  # 화면을 즉시 재실행하여 입력창을 잠금(disabled=True) 상태로 렌더링
  st.rerun()

# 'generating'이 True일 때만 실제 API 호출 및 응답 출력 실행
if st.session_state.generating:
  with st.chat_message("assistant"):
    #1차 AI응답 요청(도구 사용 여부 판단)
    with st.spinner("질문을 분석하고 있습니다..."):
      response = model_tools.invoke(st.session_state.messages)
      st.session_state.messages.append(response)

    # Tool(함수) 호출이 필요한경우(입력창 잠금 상태 유지)
    if response.tool_calls:
      with st.spinner("금융 데이터를 실시간으로 조회하고 있습니다..."):
        for tool_call in response.tool_calls:          
            fn_name = t.tools_map[tool_call['name']] #함수이름
            tool_output = fn_name.invoke(tool_call["args"]) #함수 실행

            
            # 도구 사용결과 message에 저장
            st.session_state.messages.append(
              {'role':'tool',"tool_call_id":tool_call["id"], "content": str(tool_output)}
            )

      final_res = model.invoke(st.session_state.messages)
      st.session_state.messages.append(final_res)
      st.write(final_res.content)

    else:
      #일반 대화응답 출력
      st.write(response.content)

  # 모든 도구 실행과 답변 생성이 끝났으므로 잠금 해제 후 화면 갱신
  st.session_state.generating = False
  st.rerun()  # 2차 재실행: 입력창 disabled=False로 복귀