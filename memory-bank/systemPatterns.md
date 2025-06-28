# DreamSense 시스템 패턴

## 시스템 아키텍처

### 전체 아키텍처 (마이크로서비스 지향)
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Gateway   │    │   ML Pipeline   │
│   (Streamlit)   │◄──►│   (FastAPI)     │◄──►│   (Python)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Database      │
                       │ (SQLite/Postgres)│
                       └─────────────────┘
```

### MVP 아키텍처 (단순화)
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

## 주요 기술 결정사항

### 언어 및 프레임워크
- **Python 3.8+**: 메인 개발 언어
- **Streamlit**: MVP 웹 프레임워크
- **FastAPI**: 프로덕션 API (2단계)
- **SQLite**: 개발용 DB, PostgreSQL (프로덕션)

### NLP 스택
- **spaCy**: 기본 텍스트 처리
- **NLTK**: 감정 분석 및 텍스트 분석
- **Transformers**: BERT/GPT 모델 (2단계)
- **scikit-learn**: 기본 ML 파이프라인

### 데이터 처리
- **pandas**: 데이터 조작 및 분석
- **numpy**: 수치 계산
- **SQLAlchemy**: ORM (데이터베이스 추상화)

### 시각화
- **Plotly**: 인터랙티브 차트
- **Matplotlib/Seaborn**: 정적 차트
- **WordCloud**: 키워드 시각화

## 설계 패턴

### 1. Repository Pattern (데이터 액세스)
```python
# 데이터베이스 추상화
class DreamRepository:
    def save_dream(self, dream_data)
    def get_dreams_by_user(self, user_id)
    def get_dreams_by_date_range(self, start, end)
```

### 2. Pipeline Pattern (NLP 처리)
```python
# 단계별 데이터 처리
class NLPPipeline:
    def __init__(self):
        self.steps = [
            TextPreprocessor(),
            EmotionAnalyzer(),
            KeywordExtractor(),
            FeatureEngineer()
        ]
```

### 3. Strategy Pattern (분석 방법)
```python
# 다양한 분석 전략
class AnalysisStrategy:
    - BasicAnalysis
    - AdvancedAnalysis
    - PersonalizedAnalysis
```

### 4. Observer Pattern (실시간 업데이트)
```python
# UI 상태 관리
class DreamAnalysisObserver:
    def update(self, analysis_result)
```

## 컴포넌트 관계

### Core Components
```
DreamInput ──┐
             ├──► NLPProcessor ──► MLAnalyzer ──► ResultViewer
DataStorage ──┘                      │
                                     ▼
                              VisualizationEngine
```

### Component Dependencies
- **DreamInput**: 사용자 입력 처리
- **NLPProcessor**: 텍스트 분석 엔진
- **MLAnalyzer**: 머신러닝 예측
- **DataStorage**: 데이터 영속성
- **ResultViewer**: 결과 표시
- **VisualizationEngine**: 차트 생성

## 중요한 구현 경로

### Critical Path 1: 데이터 흐름
```
User Input → Text Preprocessing → Feature Extraction → Analysis → Visualization
```

### Critical Path 2: 모델 훈련
```
Raw Data → Data Cleaning → Feature Engineering → Model Training → Validation
```

### Critical Path 3: 실시간 분석
```
Dream Text → Tokenization → Embedding → Prediction → Real-time Results
```

## 데이터 플로우

### 입력 데이터 플로우
```
사용자 입력 (텍스트) 
    ↓
텍스트 전처리 (정제, 토큰화)
    ↓
특성 추출 (감정, 키워드, 길이 등)
    ↓
데이터베이스 저장
    ↓
분석 큐에 추가
```

### 분석 데이터 플로우
```
저장된 꿈 데이터
    ↓
NLP 파이프라인 처리
    ↓
머신러닝 모델 예측
    ↓
결과 집계 및 시각화
    ↓
사용자 대시보드 업데이트
```

## 보안 고려사항

### 데이터 보호
- **암호화**: 저장 데이터 AES-256 암호화
- **익명화**: 개인 식별 정보 제거
- **접근 제어**: 사용자별 데이터 격리
- **감사 로그**: 데이터 접근 기록

### API 보안
- **인증**: JWT 토큰 기반
- **권한 부여**: 역할 기반 접근 제어
- **입력 검증**: SQL 인젝션 방지
- **HTTPS**: 모든 통신 암호화

## 성능 고려사항

### 응답 시간 최적화
- **캐싱**: Redis 기반 결과 캐싱
- **비동기 처리**: Celery 백그라운드 작업
- **DB 최적화**: 인덱싱 및 쿼리 최적화
- **모델 최적화**: 경량화된 NLP 모델

### 확장성 설계
- **수평 확장**: 마이크로서비스 아키텍처
- **로드 밸런싱**: Nginx 리버스 프록시
- **데이터 파티셔닝**: 사용자별 데이터 분산

## 확장성 전략

### 단계별 확장 계획
1. **MVP**: 단일 Streamlit 앱
2. **Stage 2**: FastAPI + 마이크로서비스
3. **Stage 3**: 클라우드 네이티브 (K8s)
4. **Stage 4**: 글로벌 배포 (CDN)

### 기술적 확장 포인트
- **서비스 분리**: NLP, ML, DB 서비스 독립화
- **API 게이트웨이**: 중앙화된 요청 처리
- **메시지 큐**: 비동기 작업 처리
- **모니터링**: 실시간 성능 추적

## 테스팅 전략

### 테스트 피라미드
```
E2E Tests (UI + Integration)
        ↑
Integration Tests (API + DB)
        ↑
Unit Tests (Functions + Classes)
```

### 테스트 유형
- **단위 테스트**: NLP 함수, ML 모델
- **통합 테스트**: API 엔드포인트
- **성능 테스트**: 응답 시간, 처리량
- **보안 테스트**: 입력 검증, 권한

### 테스트 도구
- **pytest**: Python 테스트 프레임워크
- **unittest.mock**: 모킹 라이브러리
- **locust**: 성능 테스트
- **bandit**: 보안 스캔

## 업데이트 히스토리
- 2025-06-28: DreamSense 시스템 아키텍처 및 패턴 정의
