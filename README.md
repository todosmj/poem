# ws_python

LangChain과 Streamlit 기반의 LLM 실습 및 애플리케이션 프로젝트입니다.  
공통 LLM 설정 모듈(`core`)을 패키지 형태로 분리하여, 여러 실습 및 앱(`langchain/poem` 등)에서 재사용할 수 있도록 구성했습니다.

---

## 📁 프로젝트 구조

```text
ws_python/
├── core/                         # 공통 LLM 연결 및 설정 모듈
│   └── config_llm.py             # connectModel() 등 모델 초기화 로직
├── langchain/
│   └── poem/                     # AI 시인 앱
│       ├── main.py               # CLI / 기본 실행 스크립트
│       └── poem_streamlit.py     # Streamlit 웹 UI 앱
├── main.py                       # 루트 실행 스크립트
├── pyproject.toml                # 패키지 빌드 및 경로 설정 (editable install)
├── requirements.txt              # 배포 및 의존성 패키지 목록
├── .env                          # 로컬 환경변수 (Git 제외)
└── .gitignore
```

---

## ⚙️ 로컬 환경 설정

### 1. 가상환경 생성 및 패키지 설치

프로젝트 루트(`ws_python`)에서 `pyproject.toml` 기반 editable 설치(`-e .`)를 진행하면 하위 디렉터리 어디서든 `core` 모듈을 바로 `import`할 수 있습니다.

```bash
# 의존성 및 로컬 패키지 설치
pip install -r requirements.txt
# 또는
pip install -e .
```

### 2. 환경변수 설정 (`.env`)

프로젝트 루트에 `.env` 파일을 생성하고 사용 중인 LLM API 키를 등록합니다.

```env
OPENAI_API_KEY=your_api_key_here
```

---

## 🚀 실행 방법

반드시 **프로젝트 루트(`ws_python`)**에서 실행하세요.

### AI 시인 (Streamlit 웹 앱)
```bash
streamlit run langchain/poem/poem_streamlit.py
```

### AI 시인 (CLI 스크립트)
```bash
python langchain/poem/main.py
```

---

## ☁️ Streamlit Community Cloud 배포

1. GitHub 저장소에 `core/`, `langchain/`, `pyproject.toml`, `requirements.txt`를 푸시합니다. (`.env` 및 `*.egg-info/`는 `.gitignore`로 제외)
2. [Streamlit Community Cloud](https://share.streamlit.io)에서 **New app**을 생성하고 아래와 같이 설정합니다.
   - **Main file path**: `langchain/poem/poem_streamlit.py`
3. **Advanced settings → Secrets**에 `.env`와 동일한 환경변수를 TOML 형식으로 입력한 뒤 **Deploy**를 실행합니다.

```toml
OPENAI_API_KEY = "your_api_key_here"
```