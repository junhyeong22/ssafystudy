import streamlit as st
import pdfplumber
import re
import google.generativeai as genai

# --- 1. 보안 설정 및 AI 초기화 ---
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('models/gemini-2.5-flash')
except KeyError:
    st.error("보안 경고: 'GEMINI_API_KEY'가 secrets.toml에 설정되지 않았습니다.")
    st.stop()

# --- 2. 핵심 로직 함수 ---
def get_pdf_content_by_date(uploaded_file):
    """PDF에서 날짜 패턴별로 강의 내용을 분할합니다. 날짜가 없으면 전체 내용을 반환합니다."""
    text_content = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text_content += extracted + "\n"

    # [2026-01-19] 형태의 날짜를 기준으로 분할
    date_regex = r"(\[\d{4}-\d{2}-\d{2}\])"
    segments = re.split(date_regex, text_content)

    date_data = {}
    for i in range(1, len(segments), 2):
        date_key = segments[i].strip("[]")
        content = segments[i+1].strip()
        date_data[date_key] = content

    # 날짜 패턴이 없으면 전체 내용을 단일 항목으로 처리
    if not date_data and text_content.strip():
        date_data["전체"] = text_content.strip()

    return date_data

def run_ai_generator(date, content, special_note):
    """사용자 요청 사항을 포함하여 마크다운 블로그를 생성합니다."""
    date_label = f"{date}의 강의 내용을 바탕으로" if date != "전체" else "아래 강의 내용을 바탕으로"

    prompt = f"""
{date_label} Velog용 기술 블로그 포스트를 작성하세요.

## 목표
- 프로그래밍 주제를 체계적으로 정리하여 독자가 이해하기 쉽게 전달
- 실용적인 예제 코드와 명확한 설명 제공

## 개념 설명 구조
- **핵심 개념**: 주제의 정의와 중요성
- **작동 원리**: 내부적으로 어떻게 동작하는가 (비유나 그림을 통한 이해)
- **실제 사용 사례**: 언제, 왜 사용하는가
- **주의사항**: 흔한 실수와 베스트 프랙티스

## 실습 코드
- 간단한 예제부터 점진적으로 복잡도 증가
- 주석으로 코드 설명

[강의 원문]
{content}

[요청 사항]
{special_note if special_note else "없음 (전체 내용을 균형 있게 요약)"}

[포맷 요구사항]
1. 제목: 주제를 명확히 보여주는 세련된 제목
2. 구조: 간결한 목차 → 핵심 개념 설명 → 추가 설명 → 코드/명령어 블록 → 추가 팁
3. 디자인: 가독성을 위해 이모지와 인용문(>), 표(Table)를 적극 활용
4. 언어: 전문적이고 간결한 개발자 톤앤매너 유지
5. 불필요한 격려 문구나 마무리 인사 없이 본문만 작성
"""
    response = model.generate_content(prompt)
    return response.text

# --- 3. Streamlit UI ---
st.set_page_config(page_title="SSAFY TIL Bot", layout="wide")
st.title("📂 블로그 자동 생성기")
st.markdown("강의 노트를 PDF로 올리면 날짜별로 분석하여 블로그 초안을 만들어줍니다.")

file = st.file_uploader("강의 노트 PDF 업로드", type="pdf")

if file:
    parsed_data = get_pdf_content_by_date(file)
    dates = list(parsed_data.keys())

    if dates:
        col1, col2 = st.columns([1, 2])

        with col1:
            target_date = st.selectbox("정리할 날짜 선택", dates)
            user_focus = st.text_area(
                "🎯 이번 포스팅에서 강조할 포인트나 요청 사항",
                placeholder="예: 'Git 영역의 3가지 구조를 그림 그리듯 상세히 설명해줘', '비전공자도 알기 쉽게 비유를 섞어줘'"
            )
            generate_btn = st.button(f"{target_date} 블로그 생성하기")

        with col2:
            if generate_btn:
                with st.spinner("AI가 강의 내용을 분석하는 중..."):
                    result_md = run_ai_generator(target_date, parsed_data[target_date], user_focus)

                    st.subheader("✅ 생성된 마크다운 결과")
                    tab_preview, tab_code = st.tabs(["미리보기", "Raw 코드"])

                    with tab_preview:
                        st.markdown(result_md)
                    with tab_code:
                        st.code(result_md, language="markdown")

                    st.download_button(
                        "파일로 저장 (.md)",
                        result_md,
                        file_name=f"SSAFY_{target_date}_TIL.md"
                    )
    else:
        st.warning("PDF에서 텍스트를 추출할 수 없습니다.")
