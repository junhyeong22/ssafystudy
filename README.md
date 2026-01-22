# 🚀 SSAFY TIL Blog Automation Bot

SSAFY 교육 과정 중 구글 독스로 정리한 강의 노트를 PDF로 변환하여 업로드하면, **Gemini AI**가 이를 분석하여 **Velog**에 최적화된 학습 블로그 포스트(Markdown)로 자동 변환해주는 도구입니다.

## ✨ 주요 기능
- **날짜별 자동 분류**: PDF 내의 `[YYYY-MM-DD]` 패턴을 인식하여 날짜별로 강의 내용을 자동 분할합니다.
- **AI 맞춤형 요약**: Gemini 1.5 Pro 모델을 사용하여 텍스트와 핵심 명령어를 체계적으로 정리합니다.
- **사용자 커스텀 요청**: 특정 개념(예: Git, Python 기초 등)을 더 강조하거나 상세히 설명하도록 AI에게 실시간으로 요청할 수 있습니다.
- **보안 강화**: Streamlit Secrets 기능을 활용하여 API 키를 안전하게 관리합니다.

## 🛠️ 개발 환경 및 기술 스택
- **Language**: Python 3.10+
- **Framework**: Streamlit
- **AI 모델**: Google Gemini 1.5 Pro
- **Library**: `pdfplumber` (PDF 파싱), `google-generativeai`

## 📦 설치 및 실행 방법

### 1. 저장소 복제
```bash
git clone [https://github.com/your-username/ssafy-blog-automation.git](https://github.com/your-username/ssafy-blog-automation.git)
cd ssafy-blog-automation
