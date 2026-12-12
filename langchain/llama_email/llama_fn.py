from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM

def getLLMResponse(form_input, email_sender, email_recipient, language, email_tone, email_length):
    """
    getLLMResponse 함수는 주어진 입력을 사용하여 Llama 모델로부터 맞춤형 이메일을 생성합니다.

    매개변수:
    - form_input: 사용자가 입력한 이메일 핵심 주제 및 내용.
    - email_sender: 이메일을 보내는 사람의 이름/직급.
    - email_recipient: 이메일을 받는 사람의 이름/직급.
    - language: 이메일이 최종 생성될 언어 (예: "한국어", "영어" 등).
    - email_tone: 사이드바에서 선택한 이메일의 말투 (예: "비즈니스 격식체").
    - email_length: 사이드바에서 선택한 본문 분량 (예: "간결하게", "기본", "상세하게").

    반환값:
    - LLM이 생성한 완성된 이메일 본문 텍스트.
    """
# 1. 언어 매핑
    lang_map = {
        "한국어": "Korean",
        "영어": "English",
        "프랑스어": "French",
        "일본어": "Japanese (日本語)"
    }
    target_language = lang_map.get(language, language)

    # 2. 어조(Tone) 매핑: 번역체 직역을 막고 자연스러운 비즈니스 매너 유도
    tone_map = {
        "비즈니스 격식체": "Formal, professional, and courteous business tone following standard workplace etiquette",
        "부드러운/친근한": "Warm, polite, and friendly tone. Use natural cultural phrasing and genuine appreciation, avoiding awkward literal translation",
        "캐주얼": "Casual, direct, and conversational tone",
        "단호한/공식적인": "Direct, assertive, and authoritative business tone"
    }
    target_tone = tone_map.get(email_tone, email_tone)

    # 3. 분량(Length) 매핑: '간결하게'에서도 최소한의 인사말/호칭은 유지하도록 보강
    length_map = {
        "간결하게": "Concise (brief polite greeting, 2-3 clear key points, and a short friendly closing)",
        "기본": "Standard business length (well-structured with greeting, context, request, and closing)",
        "상세하게": "Detailed and comprehensive (full background context, polite elaboration, and explicit next steps)"
    }
    target_length = length_map.get(email_length, email_length)
    
    # 4. 로컬 Llama 3.1 8B 모델 연결
    llm = OllamaLLM(model="llama3.1:8b", temperature=0.3)

    # 언어별 접두사(Prefix) 설정
    if language == "일본어":
        prefix = "件名:\n\n本文:\n"
    elif language == "한국어":
        prefix = "제목:\n\n본문:\n"
    else:
        prefix = "Subject:\n\nBody:\n"
    
    # 5. 프롬프트 포함하기 위한 템플릿 설계    
    template = """
    당신은 글로벌 비즈니스 이메일 전문 작성 비서입니다. 
    아래 지침과 정보를 바탕으로 즉시 발송 가능한 완성도 높은 이메일을 작성하세요.

    [작성 요구사항]
    1. 언어 제한: 제목(Subject)과 본문 전체를 반드시 100% '{target_language}'로만 작성하세요.
    2. 어조 지침: {target_tone}
    3. 분량 지침: {target_length}
    4. 출력 형식: 부가적인 인사말(예: "아래는 이메일입니다")이나 한국어 설명 문구는 일절 제외하고 오직 이메일 완성본(Subject 및 Body)만 출력하세요.

    [이메일 정보]
    - 발신자: {sender}
    - 수신자: {recipient}
    - 핵심 주제 및 내용: {email_topic}

    {prefix}"""
    # prefix 글자를 미리 템플릿에 넣기
    template = template.replace("{prefix}", prefix)

    # 3. 랭체인 PromptTemplate 설정 (email_length 변수 추가)
    prompt = PromptTemplate(
        input_variables=[
            "email_topic",
            "sender", 
            "recipient", 
            "target_language", 
            "target_tone", 
            "target_length"
        ],
        template=template,
    )

    # 4. 프롬프트에 모든 값 매핑
    formatted_prompt = prompt.format(
        email_topic=form_input, 
        sender=email_sender, 
        recipient=email_recipient, 
        target_language=target_language,
        target_tone=target_tone,
        target_length=target_length
    )
    
    response = llm.invoke(formatted_prompt)
    print(target_language)
    print(response)
    print(prefix)
    return response