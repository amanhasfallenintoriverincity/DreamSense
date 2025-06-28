# DreamSense 기술 컨텍스트

## 사용 기술

### Core Technology Stack
- **언어**: Python 3.8+
- **웹 프레임워크**: 
  - Streamlit (MVP)
  - FastAPI (프로덕션)
- **데이터베이스**: 
  - SQLite (개발)
  - PostgreSQL (프로덕션)

### NLP & ML Libraries
```python
# 자연어 처리
spacy>=3.4.0           # 기본 NLP 파이프라인
nltk>=3.7              # 감정 분석, 토큰화
transformers>=4.21.0   # BERT/GPT 모델
textblob>=0.17.1       # 간단한 감정 분석

# 머신러닝
scikit-learn>=1.1.0    # 기본 ML 알고리즘
tensorflow>=2.9.0      # 딥러닝 (선택적)
xgboost>=1.6.0         # 그래디언트 부스팅

# 데이터 처리
pandas>=1.4.0          # 데이터 조작
numpy>=1.21.0          # 수치 계산
```

### Visualization & UI
```python
# 시각화
plotly>=5.9.0          # 인터랙티브 차트
matplotlib>=3.5.0      # 기본 차트
seaborn>=0.11.0        # 통계 시각화
wordcloud>=1.8.0       # 워드클라우드

# 웹 UI
streamlit>=1.12.0      # MVP 웹앱
fastapi>=0.78.0        # REST API
uvicorn>=0.18.0        # ASGI 서버
```

### Database & Storage
```python
# ORM & Database
sqlalchemy>=1.4.0      # SQL ORM
sqlite3               # 내장 DB (개발용)
psycopg2>=2.9.0       # PostgreSQL 드라이버

# 데이터 직렬화
pickle                # 모델 저장
joblib>=1.1.0         # 대용량 데이터 저장
```

## 개발 환경 설정

### 기본 환경
- **운영체제**: Windows 11
- **홈 디렉토리**: C:/Users/admin
- **작업 디렉토리**: c:/Users/admin/Desktop/swchall
- **시간대**: Asia/Seoul (UTC+9)

### Python 환경
```bash
# 가상환경 생성
python -m venv dreamsense_env

# 가상환경 활성화 (Windows)
dreamsense_env\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

### 개발 도구
- **에디터**: VSCode
- **터미널**: Windows CMD / PowerShell
- **패키지 관리**: pip + requirements.txt
- **노트북**: Jupyter Lab (데이터 분석용)

### VSCode 확장
```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-toolsai.jupyter",
    "ms-vscode.vscode-json"
  ]
}
```

## 기술적 제약사항

### 환경 제약
- **플랫폼**: Windows 환경 우선 지원
- **Python 버전**: 3.8 이상 (호환성)
- **메모리**: 최소 8GB RAM (NLP 모델 로딩)
- **저장공간**: 최소 2GB (모델 + 데이터)

### 성능 제약
- **응답시간**: 3초 이내 분석 완료
- **동시사용자**: 초기 10명, 확장 100명
- **모델 크기**: 500MB 이하 (배포 고려)

### 보안 제약
- **데이터 암호화**: 필수
- **개인정보 보호**: GDPR 준수
- **입력 검증**: SQL 인젝션 방지

## 의존성 관리

### requirements.txt
```txt
# Web Framework
streamlit>=1.12.0
fastapi>=0.78.0
uvicorn[standard]>=0.18.0

# NLP & ML
spacy>=3.4.0
nltk>=3.7
transformers>=4.21.0
scikit-learn>=1.1.0
textblob>=0.17.1

# Data Processing
pandas>=1.4.0
numpy>=1.21.0
sqlalchemy>=1.4.0

# Visualization
plotly>=5.9.0
matplotlib>=3.5.0
seaborn>=0.11.0
wordcloud>=1.8.0

# Development
pytest>=7.1.0
black>=22.0.0
flake8>=4.0.0
```

### 언어 모델 설치
```bash
# spaCy 한국어 모델
python -m spacy download ko_core_news_sm

# NLTK 데이터
python -c "import nltk; nltk.download('vader_lexicon')"
python -c "import nltk; nltk.download('punkt')"
```

## 도구 사용 패턴

### 개발 워크플로우
```mermaid
graph TD
    A[VSCode 코드 작성] --> B[Jupyter 데이터 분석]
    B --> C[pytest 테스트]
    C --> D[Streamlit 로컬 실행]
    D --> E[Git 커밋]
    E --> F[배포]
```

### 코딩 표준
```python
# Black 포매터 설정
line-length = 88
target-version = ['py38']

# Flake8 린터 설정
max-line-length = 88
extend-ignore = E203, W503
```

### 문서화 패턴
- **코드**: Google Style Docstrings
- **API**: FastAPI 자동 문서화
- **프로젝트**: Markdown + 메모리 뱅크

## 버전 관리

### Git 구조
```
main (프로덕션)
├── develop (개발)
├── feature/nlp-pipeline
├── feature/web-ui
└── hotfix/bug-fixes
```

### 커밋 컨벤션
```
feat: 새로운 기능 추가
fix: 버그 수정
docs: 문서 수정
style: 코드 스타일 변경
refactor: 코드 리팩토링
test: 테스트 추가/수정
```

## 빌드 및 배포

### 로컬 개발
```bash
# 개발 서버 실행
streamlit run app.py

# API 서버 실행
uvicorn main:app --reload
```

### 프로덕션 배포
```dockerfile
# Dockerfile
FROM python:3.8-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

### CI/CD (향후)
- **GitHub Actions**: 자동 테스트 및 배포
- **Docker**: 컨테이너화
- **AWS/GCP**: 클라우드 배포

## 모니터링 및 로깅

### 로깅 설정
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dreamsense.log'),
        logging.StreamHandler()
    ]
)
```

### 성능 모니터링
- **Streamlit**: 내장 성능 메트릭
- **FastAPI**: Prometheus + Grafana (향후)
- **DB**: SQLAlchemy 쿼리 로깅

### 에러 추적
- **로컬**: Python logging
- **프로덕션**: Sentry (향후)

## 테스트 전략

### 테스트 구조
```
tests/
├── unit/           # 단위 테스트
├── integration/    # 통합 테스트
├── e2e/           # E2E 테스트
└── fixtures/      # 테스트 데이터
```

### 테스트 실행
```bash
# 모든 테스트 실행
pytest

# 커버리지 포함
pytest --cov=src

# 특정 테스트만
pytest tests/unit/test_nlp.py
```

## 환경별 설정

### 개발 환경
```python
# config/development.py
DEBUG = True
DATABASE_URL = "sqlite:///dreamsense_dev.db"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
```

### 프로덕션 환경
```python
# config/production.py
DEBUG = False
DATABASE_URL = os.getenv("DATABASE_URL")
ALLOWED_HOSTS = ["yourdomain.com"]
```

## 업데이트 히스토리
- 2025-06-28: DreamSense 기술 스택 및 개발 환경 정의
