import streamlit as st
import requests
import time

# n8n Webhook URL
N8N_URL = "https://alswlalswl1.app.n8n.cloud/webhook/d59d49ef-eb54-49da-a136-4f340be5ea48"

st.set_page_config(page_title="n8n 챗봇", page_icon="🤖")
st.title("🤖 n8n Webhook 기반 챗봇")

# 세션 저장소 초기화
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

def stream_text(text, delay=0.03):
    """텍스트를 한 글자씩 스트리밍하는 제너레이터"""
    words = text.split()
    for i, word in enumerate(words):
        if i == 0:
            yield word
        else:
            yield " " + word
        time.sleep(delay)

# 채팅 UI 렌더링 (이전 대화)
for role, msg in st.session_state.chat_history:
    if role == "user":
        with st.chat_message("user"):
            st.write(msg)
    else:
        with st.chat_message("assistant"):
            st.write(msg)

# 채팅 입력창
user_input = st.chat_input("메시지를 입력하세요")

if user_input:
    # 사용자 질문 표시 및 히스토리에 추가
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.chat_history.append(("user", user_input))

    # 챗봇 응답을 위한 메시지 컨테이너 생성
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        bot_reply = ""
        
        try:
            params = {"chatInput": user_input, "sessionId": "abc"}
            r = requests.get(N8N_URL, params=params, timeout=60)
            data = r.json()

            # output 필드 체크
            if "output" in data:
                bot_reply = data["output"]
            else:
                bot_reply = f"⚠️ 응답에 'output' 키가 없습니다.\n\n받은 데이터: {data}"

        except Exception as e:
            bot_reply = f"❌ 오류 발생: {e}"
        
        # 스트리밍 형식으로 텍스트 출력
        full_response = ""
        for chunk in stream_text(bot_reply):
            full_response += chunk
            message_placeholder.write(full_response + "▌")
        
        # 최종 메시지 표시 (커서 제거)
        message_placeholder.write(full_response)
        
        # 채팅 히스토리에 저장
        st.session_state.chat_history.append(("bot", bot_reply))
