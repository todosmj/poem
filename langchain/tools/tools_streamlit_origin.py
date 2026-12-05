import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import  HumanMessage, SystemMessage, ToolMessage
import streamlit as st
import tools_yfinace as t

#  API 키 설정
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

#  모델 생성 및 도구 바인딩
model = init_chat_model(
    model="gpt-5.5",
    api_key=api_key,
    timeout=120,
    max_retries=3,
)
model_tools = model.bind_tools(t.tools)

st.title("📊 실시간 주식 분석 chatbot 💬")

#  세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        SystemMessage(content="너는 주식 전문 상담사야")
    ]
# 답변 생성중 확인
if "generating" not in st.session_state:
    st.session_state.generating = False

#  이전 대화 기록 렌더링
for msg in st.session_state.messages:
    if isinstance(msg, (SystemMessage, ToolMessage)):
        continue

    # 빈 메시지(도구 호출 전용 AIMessage 등)는 화면에 그리지 않음
    if not msg.content:
        continue

    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    st.chat_message(role).write(msg.content)

# 사용자 입력창 (답변 생성 중 disabled 처리)
prompt = st.chat_input(
    placeholder=(
        "메시지를 입력하세요..."
        if not st.session_state.generating
        else "답변을 생성하는 중입니다..."
    ),
    disabled=st.session_state.generating,
    key="chat_input",# 동일한 위젯으로 인식시켜 rerun 시 입력창이 2개로 겹치는 버그 방지
)

# 사용자 입력 처리 및 AI 응답
if prompt:
    if not api_key:
        st.error("API key가 설정되지 않았습니다.")
        st.stop()

    st.session_state.messages.append(HumanMessage(content=prompt))
    st.session_state.generating = True
    st.rerun()  # 화면을 새로고침하여 disabled=True가 적용된 입력창을 렌더링시킴

if st.session_state.generating:
    # 답변 생성 및 도구 실행 과정 스피너 처리
    with st.chat_message("assistant"):
        with st.spinner("주식 데이터를 분석하고 답변을 준비하는 중입니다..."):
            # 1차 호출: 도구 사용 여부 판단
            response = model_tools.invoke(st.session_state.messages)
            st.session_state.messages.append(response)

            # 도구 호출이 필요한 경우
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    selected_tool = t.tools_map[tool_call["name"]]
                    tool_output = selected_tool.invoke(tool_call["args"])

                    # 도구 실행 결과를 ToolMessage 형태로 저장
                    st.session_state.messages.append(
                        ToolMessage(
                            tool_call_id=tool_call["id"],
                            content=str(tool_output),
                        )
                    )
                # 2차 호출: 도구 실행 결과를 바탕으로 최종 답변 생성
                final_res = model.invoke(st.session_state.messages)
                st.session_state.messages.append(final_res)
                st.write(final_res.content)
            else:
                # 일반 대화 응답 출력
                st.write(response.content)
    # 모든 처리가 끝나면 플래그 해제 후 화면 갱신 (입력창 즉시 활성화)
    st.session_state.generating = False
    st.rerun()