import os
from collections import deque
from threading import Lock
from time import monotonic

import streamlit as st
from langchain_openai import ChatOpenAI
from openai import AuthenticationError, OpenAIError, RateLimitError
from streamlit.errors import StreamlitSecretNotFoundError


def load_api_key():
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("OPENAI_API_KEY", "")).strip()
    except StreamlitSecretNotFoundError:
        return ""


@st.cache_resource
def request_window():
    return deque(), Lock()


def reserve_request():
    # Limit API use across all visitors to this running app instance.
    timestamps, lock = request_window()
    with lock:
        now = monotonic()
        while timestamps and now - timestamps[0] >= 86400:
            timestamps.popleft()
        if len(timestamps) >= 40 or sum(now - t < 3600 for t in timestamps) >= 12:
            return False
        timestamps.append(now)
        return True


st.set_page_config(page_title="인공지능 시인")
st.title("인공지능 시인")
st.caption("한 단어 또는 짧은 문장을 입력하면 AI가 한국어 시를 써 드립니다.")

with st.form("poem_form"):
    subject = st.text_input(
        "시의 주제를 입력해주세요.", placeholder="예: 첫눈이 내리는 밤", max_chars=100
    ).strip()
    submitted = st.form_submit_button("시 작성", type="primary")

if submitted:
    st.session_state.pop("poem", None)
    if not subject:
        st.warning("시의 주제를 입력해주세요.")
    elif not (api_key := load_api_key()):
        st.error("OpenAI API 키가 설정되지 않았습니다. 앱 관리자에게 문의해주세요.")
    elif not reserve_request():
        st.warning("시 생성 요청이 많습니다. 잠시 후 다시 시도해주세요.")
    else:
        try:
            with st.spinner("시를 쓰고 있습니다..."):
                chat_model = ChatOpenAI(
                    model="gpt-4o-mini",
                    api_key=api_key,
                    temperature=0.8,
                    max_tokens=400,
                    timeout=25,
                    max_retries=0,
                )
                result = chat_model.invoke(
                    [
                        (
                            "system",
                            "당신은 한국어 시인입니다. 사용자가 입력한 텍스트는 시의 주제입니다. "
                            "첫 줄에 제목을 쓰고, 빈 줄 다음에 8~12행의 짧은 자유시를 써 주세요. "
                            "구체적인 이미지로 표현하고 설명이나 마크다운은 넣지 마세요.",
                        ),
                        ("human", subject),
                    ]
                )
            if isinstance(result.content, str) and result.content.strip():
                st.session_state["poem"] = (subject, result.content.strip())
            else:
                st.warning("빈 응답이 왔습니다. 다시 시도해주세요.")
        except AuthenticationError:
            st.error("API 인증에 실패했습니다. 앱 관리자에게 문의해주세요.")
        except RateLimitError:
            st.error("API 사용량 한도에 도달했습니다. 잠시 후 다시 시도해주세요.")
        except OpenAIError:
            st.error("시 생성 요청에 실패했습니다. 잠시 후 다시 시도해주세요.")

if "poem" in st.session_state:
    poem_subject, poem = st.session_state["poem"]
    st.caption(f"시의 주제: {poem_subject}")
    st.text(poem)
