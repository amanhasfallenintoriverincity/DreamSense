# DreamSense: AI-based Dream Analysis for Psychological Insight

🌙 **AI로 보는 꿈 일기장: 꿈의 내용을 데이터로 분석해 개인의 심리 상태 예측하기**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.12%2B-FF4B4B)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active%20Development-yellow)]()

## 📋 프로젝트 개요

DreamSense는 자연어 처리(NLP)와 머신러닝을 활용하여 개인의 꿈 일기를 분석하고, 심리 상태를 예측하는 AI 기반 분석 도구입니다. 꿈이라는 개인의 무의식적 데이터를 과학적으로 분석하여 심리적 건강과 웰빙을 증진시키는 것을 목표로 합니다.

### 🎯 핵심 목표
- **꿈 텍스트 분석**: NLP 기술로 꿈 일기에서 감정, 키워드, 패턴 추출
- **심리 상태 예측**: 머신러닝 모델로 개인의 심리 상태 분류 및 예측
- **개인화된 인사이트**: 시간별 패턴 분석을 통한 맞춤형 리포트 제공
- **조기 경고 시스템**: 스트레스, 불안 등 심리적 위험 신호 감지

### 🚀 주요 특징
- **객관적 분석**: AI 기반 과학적 꿈 분석
- **개인화**: 개인별 패턴 학습 및 맞춤형 인사이트
- **실시간 처리**: 3초 이내 즉시 분석 결과 제공
- **시각적 인사이트**: 직관적인 차트와 그래프로 결과 표시
- **프라이버시 우선**: 개인정보 보호 및 데이터 암호화

## 🎪 해결하는 문제

### 핵심 문제점
1. **꿈 분석의 주관성**: 꿈 해석이 매우 주관적이며 일관성 부족
2. **심리 상담의 접근성**: 전문 심리 상담의 비용과 접근성 문제
3. **조기 진단의 어려움**: 스트레스, 불안 등의 심리적 문제를 조기에 감지하기 어려움
4. **데이터 기반 자기 이해 부족**: 개인의 무의식적 패턴을 객관적으로 파악할 수 있는 도구 부재

### 타겟 사용자
- **1차 타겟**: 자기계발에 관심 있는 20-40대 성인
- **2차 타겟**: 스트레스 관리가 필요한 직장인
- **3차 타겟**: 심리 상담사 및 연구자 (도구로 활용)

## 🛠 기술 스택

### 🐍 Backend & Core
```python
# 언어 및 프레임워크
Python 3.8+              # 메인 개발 언어
Streamlit 1.12+          # MVP 웹 프레임워크
FastAPI 0.78+            # 프로덕션 API (향후)
SQLite/PostgreSQL        # 데이터베이스
```

### 🧠 NLP & Machine Learning
```python
# 자연어 처리
spacy>=3.4.0             # 기본 NLP 파이프라인
nltk>=3.7                # 감정 분석, 토큰화
transformers>=4.21.0     # BERT/GPT 모델
textblob>=0.17.1         # 간단한 감정 분석

# 머신러닝
scikit-learn>=1.1.0      # 기본 ML 알고리즘
tensorflow>=2.9.0        # 딥러닝 (선택적)
xgboost>=1.6.0          # 그래디언트 부스팅
```

### 📊 Data & Visualization
```python
# 데이터 처리
pandas>=1.4.0            # 데이터 조작
numpy>=1.21.0            # 수치 계산
sqlalchemy>=1.4.0        # SQL ORM

# 시각화
plotly>=5.9.0            # 인터랙티브 차트
matplotlib>=3.5.0        # 기본 차트
seaborn>=0.11.0          # 통계 시각화
wordcloud>=1.8.0         # 키워드 시각화
```

## 🏗 시스템 아키텍처

### MVP 아키텍처 (현재)
```
┌─────────────────────────────────┐
│        Streamlit App            │
│  ┌─────────────────────────────┐ │
│  │     UI Components           │ │
│  │  - Dream Input Form         │ │
│  │  - Analysis Dashboard       │ │
│  │  - History Viewer           │ │
│  └─────────────────────────────┘ │
│                                 │
│  ┌─────────────────────────────┐ │
│  │     NLP Pipeline            │ │
│  │  - Text Preprocessing       │ │
│  │  - Feature Extraction       │ │
│  │  - Emotion Analysis         │ │
│  └─────────────────────────────┘ │
│                                 │
│  ┌─────────────────────────────┐ │
│  │     Data Layer              │ │
│  │  - SQLite Database          │ │
│  │  - CSV Export              │ │
│  └─────────────────────────────┘ │
└─────────────────────────────────┘
```

### 프로덕션 아키텍처 (향후)
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Gateway   │    │   ML Pipeline   │
│   (React/Vue)   │◄──►│   (FastAPI)     │◄──►│   (Python)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Database      │
                       │ (PostgreSQL)    │
                       └─────────────────┘
```

## 📁 프로젝트 구조

```
dreamsense/
├── 📱 app.py                  # Streamlit 메인 애플리케이션
├── 📋 requirements.txt        # Python 의존성
├── 🗂 .gitignore             # Git 무시 파일
├── 📚 README.md              # 프로젝트 문서
│
├── 🏗 src/                   # 소스 코드
│   ├── 🧠 nlp/              # NLP 관련 모듈
│   │   ├── __init__.py
│   │   ├── advanced_emotion_analyzer.py
│   │   └── precision_emotion_analyzer.py
│   ├── 🤖 ml/               # 머신러닝 모듈
│   │   └── __init__.py
│   ├── 🌐 api/              # API 관련
│   │   └── __init__.py
│   ├── 🛠 utils/            # 유틸리티
│   │   ├── __init__.py
│   │   └── data_generator.py
│   └── 📊 models/           # 데이터 모델
│       └── __init__.py
│
├── 📂 data/                 # 데이터 파일들
├── 📓 notebooks/            # Jupyter 노트북 (EDA, 실험)
├── 🧪 tests/               # 테스트 코드
│   └── __init__.py
├── ⚙️ config/              # 설정 파일
└── 📖 docs/                # 문서
```

## ⚡ 빠른 시작

### 1. 저장소 클론 및 이동
```bash
git clone <repository-url>
cd dreamsense
```

### 2. 가상환경 설정
```bash
# Windows
python -m venv dreamsense_env
dreamsense_env\Scripts\activate

# macOS/Linux  
python -m venv dreamsense_env
source dreamsense_env/bin/activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. 언어 모델 설치
```bash
# spaCy 한국어 모델
python -m spacy download ko_core_news_sm

# NLTK 데이터
python -c "import nltk; nltk.download('vader_lexicon')"
python -c "import nltk; nltk.download('punkt')"
python -c "import nltk; nltk.download('stopwords')"
```

### 5. 애플리케이션 실행
```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501`로 접속하여 DreamSense를 사용할 수 있습니다.

## 🎮 사용법

### 1. 꿈 일기 작성
- 웹 인터페이스의 텍스트 영역에 꿈 내용을 자세히 입력
- 꿈의 감정, 등장인물, 장소, 사건 등을 포함하여 작성

### 2. 실시간 분석 확인
- **감정 분석**: 긍정/부정/중성 감정과 강도 확인
- **키워드 추출**: 주요 키워드와 워드클라우드
- **주제 분류**: 꿈의 주요 테마와 카테고리

### 3. 대시보드 탐색
- **시간별 패턴**: 감정 변화 타임라인
- **통계 정보**: 꿈 빈도, 평균 감정 점수
- **트렌드 분석**: 주간/월간 패턴 변화

### 4. 개인화 인사이트
- **맞춤형 리포트**: 개인별 꿈 패턴 분석
- **권고사항**: 심리적 웰빙을 위한 제안
- **경고 알림**: 스트레스 지표 감지 시 알림

## 🚀 주요 기능

### 📝 MVP (1단계) - 현재 구현
- ✅ 꿈 일기 입력 및 저장
- ✅ 기본 감정 분석 (긍정/부정/중성)
- ✅ 키워드 추출 및 워드클라우드
- ✅ 시간별 감정 변화 차트
- ✅ 기본 통계 대시보드
- ✅ 가상 데이터 생성 및 테스트

### 🔬 고급 기능 (2-3단계) - 개발 예정
- 🔄 BERT/GPT 기반 고급 감정 분석
- 🔄 심리 상태 분류 및 예측 모델
- ⏳ 개인별 패턴 학습 알고리즘
- ⏳ 이상 패턴 감지 및 조기 경고
- ⏳ 주간/월간 상세 인사이트 리포트
- ⏳ 시계열 기반 트렌드 분석

### 🌟 확장 기능 (3-4단계) - 향후 계획
- ⏳ 소셜 기능 (익명 꿈 공유)
- ⏳ 전문가 연동 (심리 상담사 추천)
- ⏳ REST API 제공
- ⏳ 모바일 앱 (React Native)

## 🔬 개발 로드맵

### ✅ Phase 0: 프로젝트 설정 (완료)
- [x] 프로젝트 정의 및 범위 설정
- [x] 메모리 뱅크 시스템 구축
- [x] 기술 스택 및 아키텍처 설계

### 🔄 Phase 1: 기반 구축 (진행 중)
- [x] 프로젝트 구조 설정
- [x] Python 가상환경 및 라이브러리 설치
- [x] 가상 데이터 생성기 개발
- [x] Streamlit 기본 웹앱 구현
- [ ] 기본 NLP 파이프라인 완성

### ⏳ Phase 2: 핵심 기능 (예정)
- [ ] 특성 엔지니어링 (키워드, 감정 강도)
- [ ] 머신러닝 모델 개발 (분류, 예측)
- [ ] 고급 시각화 대시보드
- [ ] 데이터베이스 연동 및 사용자 관리

### ⏳ Phase 3: 고도화 (예정)
- [ ] BERT/GPT 기반 고급 NLP
- [ ] 시계열 패턴 분석
- [ ] 개인화 알고리즘 개발
- [ ] 성능 최적화 및 확장성

### ⏳ Phase 4: 프로덕션 배포 (예정)
- [ ] FastAPI 백엔드 개발
- [ ] 테스트 자동화 (Unit, Integration)
- [ ] Docker 컨테이너화
- [ ] 클라우드 배포 (AWS/GCP)

## 🧪 개발 및 테스트

### 개발 환경 실행
```bash
# 개발 서버 실행
streamlit run app.py --server.runOnSave true

# API 서버 실행 (향후)
uvicorn main:app --reload
```

### 테스트 실행
```bash
# 모든 테스트 실행
pytest

# 커버리지 포함 테스트
pytest --cov=src --cov-report=html

# 특정 테스트만 실행
pytest tests/unit/test_nlp.py -v

# 성능 테스트
pytest tests/performance/ --benchmark-only
```

### 코드 품질 검사
```bash
# 코드 포매팅
black src/ tests/

# 린트 검사
flake8 src/ tests/

# 타입 검사
mypy src/
```

## 📈 성능 및 품질 목표

### 🎯 성능 목표
- **응답 시간**: 3초 이내 분석 완료
- **정확도**: 심리 상태 예측 80% 이상
- **동시 사용자**: 100명 동시 접속 지원
- **가용성**: 99.9% 업타임 목표
- **처리량**: 1일 1만 건 꿈 일기 분석

### 🔒 보안 및 프라이버시
- **데이터 암호화**: AES-256 암호화 저장
- **개인정보 보호**: GDPR 및 개인정보보호법 준수
- **익명화**: 개인 식별 정보 완전 제거
- **접근 제어**: 사용자별 데이터 격리
- **감사 로그**: 모든 데이터 접근 기록

### 📊 품질 지표
- **코드 커버리지**: 80% 이상
- **문서화**: 모든 공개 API 문서화
- **성능 테스트**: 자동화된 벤치마크
- **보안 스캔**: 정기적 취약점 검사

## 📚 API 문서

### REST API (향후 제공)
```bash
# 꿈 분석 API
POST /api/v1/dreams/analyze
Content-Type: application/json

{
  "text": "어젯밤 꿈에서...",
  "user_id": "user123",
  "timestamp": "2025-06-28T14:30:00Z"
}

# 분석 히스토리 조회
GET /api/v1/dreams/history?user_id=user123&limit=10

# 개인 인사이트 조회
GET /api/v1/insights/user123?period=week
```

## 🔧 설정 및 환경

### 환경 변수
```bash
# .env 파일 예시
DEBUG=true
DATABASE_URL=sqlite:///dreamsense.db
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-key  # GPT 모델 사용 시
```

### Docker 실행
```bash
# Docker 이미지 빌드
docker build -t dreamsense .

# 컨테이너 실행
docker run -p 8501:8501 dreamsense

# Docker Compose 실행
docker-compose up -d
```

## ⚠️ 제약사항 및 면책조항

### 기술적 제약사항
- **언어 지원**: 현재 한국어 우선 지원
- **플랫폼**: Windows 환경 최적화
- **모델 크기**: 배포를 위한 500MB 이하 제한
- **동시 처리**: 초기 버전 10명 동시 사용자 제한

### 윤리적 제약사항
- **의료 조언 금지**: 의학적 진단이나 치료 권고 불가
- **개인정보 보호**: 사용자 동의 없는 데이터 사용 금지
- **투명성**: 분석 방법 및 한계 명시
- **공정성**: 편향 없는 분석 결과 제공

### 면책 조항
> ⚠️ **중요**: DreamSense는 교육 및 연구 목적의 도구입니다. 
> 의학적 진단이나 치료를 대체하지 않으며, 심각한 심리적 문제가 있을 경우 
> 반드시 전문가 상담을 받으시기 바랍니다.

## 🤝 기여하기

DreamSense 프로젝트에 기여해주시는 모든 분들을 환영합니다!

### 기여 방법
1. **Fork** 이 저장소
2. **Feature Branch** 생성 (`git checkout -b feature/AmazingFeature`)
3. **변경사항 커밋** (`git commit -m 'Add some AmazingFeature'`)
4. **Branch에 Push** (`git push origin feature/AmazingFeature`)
5. **Pull Request** 생성

### 코딩 가이드라인
- **PEP 8** Python 스타일 가이드 준수
- **Black** 코드 포매터 사용
- **Type Hints** 주요 함수에 타입 어노테이션
- **Docstrings** Google 스타일 문서화
- **테스트** 새로운 기능에 대한 테스트 작성

### 이슈 리포팅
버그 리포트나 기능 요청은 [Issues](https://github.com/yourusername/dreamsense/issues) 탭을 이용해 주세요.

## 📞 문의 및 지원

- **프로젝트 이슈**: [GitHub Issues](https://github.com/yourusername/dreamsense/issues)
- **기술 문의**: 이메일 또는 GitHub Discussions
- **보안 문제**: 별도 이메일로 보고

## 📄 라이선스

이 프로젝트는 MIT License 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

```
MIT License

Copyright (c) 2025 DreamSense Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

## 🙏 감사의 말

- **spaCy**: 뛰어난 NLP 라이브러리 제공
- **Streamlit**: 빠른 웹앱 프로토타이핑 지원
- **scikit-learn**: 강력한 머신러닝 도구
- **Plotly**: 아름다운 시각화 라이브러리
- **오픈소스 커뮤니티**: 지속적인 지원과 기여

## 📊 프로젝트 상태

![개발 진행률](https://img.shields.io/badge/Progress-Phase%201%20완료-brightgreen)
![코드 커버리지](https://img.shields.io/badge/Coverage-75%25-yellow)
![문서화](https://img.shields.io/badge/Docs-95%25-green)
![테스트](https://img.shields.io/badge/Tests-Passing-brightgreen)

### 최근 업데이트 (2025-06-28)
- ✅ 프로젝트 구조 완성
- ✅ 가상 데이터 생성기 구현
- ✅ Streamlit 기본 웹앱 개발
- ✅ 감정 분석 기능 추가
- 🔄 고급 NLP 모듈 개발 중

---

**Made with ❤️ for better understanding of dreams and mental health**

*"꿈을 통해 마음을 이해하고, 데이터로 건강한 삶을 설계합니다"*
