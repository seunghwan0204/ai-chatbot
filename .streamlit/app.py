import streamlit as st
from groq import Groq

# 1. 페이지 설정 및 제목
st.set_page_config(page_title="번개 챗봇 AI", page_icon="⚡")
st.title("⚡ 번개 챗봇 AI")
st.markdown("---")

# 2. API 키 설정 (st.secrets 사용)
try:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
except KeyError:
    st.error("Streamlit Secrets에 'GROQ_API_KEY'가 설정되지 않았습니다.")
    st.stop()

# 3. 세션 상태 초기화 (대화 기록 저장)
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "너는 코딩을 아주 쉽게 알려주는 친절한 선생님이야. 번개처럼 빠르고 명확하게 설명해줘!"}
    ]

# 4. 사이드바 구성
with st.sidebar:
    st.header("⚙️ 설정 및 관리")
    
    # 대화 내용 지우기 버튼
    if st.button("🗑️ 대화 내용 지우기"):
        st.session_state.messages = [
            {"role": "system", "content": "너는 코딩을 아주 쉽게 알려주는 친절한 선생님이야. 번개처럼 빠르고 명확하게 설명해줘!"}
        ]
        st.rerun()
    
    st.markdown("---")
    # 대화 내용 다운로드 기능
    chat_text = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.messages if m['role'] != 'system'])
    st.download_button(
        label="💾 대화 기록 저장하기",
        data=chat_text,
        file_name="lightning_chat_history.txt",
        mime="text/plain"
    )

# 5. 기존 대화 기록 화면에 표시
for message in st.session_state.messages:
    if message["role"] == "system":
        continue
    with st.chat_message(message["role"], avatar="⚡" if message["role"] == "assistant" else None):
        st.markdown(message["content"])

# 6. 사용자 입력 및 AI 답변 생성
if prompt := st.chat_input("궁금한 코딩 질문을 입력하세요!"):
    # 사용자 메시지 추가 및 표시
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 답변 생성 (llama-3.3-70b-versatile 사용)
    with st.chat_message("assistant", avatar="⚡"):
        response_placeholder = st.empty()
        full_response = ""
        
        try:
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
                stream=True,
            )

            for chunk in completion:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    response_placeholder.markdown(full_response + "▌")
            
            response_placeholder.markdown(full_response)
            # AI 답변 기록 저장
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")