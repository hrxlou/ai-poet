# 인공지능 시인 (AI Poet)

시의 주제를 입력하면 OpenAI `gpt-4o-mini`가 한국어 자유시를 작성합니다.

## 로컬 실행

1. `pip install -r requirements.txt`
2. 로컬 환경 변수 또는 `.streamlit/secrets.toml`에 `OPENAI_API_KEY`를 설정합니다.
3. `streamlit run main.py`

## Streamlit Community Cloud 배포

1. 이 폴더의 파일을 GitHub 저장소에 올립니다. `.env`나 `.streamlit/secrets.toml`은 올리지 않습니다.
2. Streamlit에서 저장소와 브랜치를 선택하고 메인 파일 경로를 `main.py`, 앱 URL을 `aipoet<학번>`으로 지정합니다.
3. **Advanced settings → Secrets**에 승인된 OpenAI 키를 `OPENAI_API_KEY = "..."` 형식으로 저장합니다. 키는 저장소, 제출문, 화면 캡처에 포함하지 않습니다.
4. 배포 주소를 열어 시 생성을 확인한 후 e-class에 앱 주소만 제출합니다.
