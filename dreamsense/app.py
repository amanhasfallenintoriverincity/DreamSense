"""
DreamSense Streamlit 웹 애플리케이션

꿈 일기 입력, 분석, 시각화를 제공하는 MVP 웹앱
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys



# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.data_generator import DreamDataGenerator
from src.nlp.advanced_emotion_analyzer import AdvancedEmotionAnalyzer
from src.nlp.precision_emotion_analyzer import PrecisionEmotionAnalyzer

# 페이지 설정
st.set_page_config(
    page_title="DreamSense - AI 꿈 분석",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS 스타일링
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .dream-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """세션 상태 초기화"""
    if 'dreams_data' not in st.session_state:
        st.session_state.dreams_data = []
    if 'generator' not in st.session_state:
        st.session_state.generator = DreamDataGenerator()
    if 'advanced_analyzer' not in st.session_state:
        st.session_state.advanced_analyzer = AdvancedEmotionAnalyzer()
    if 'precision_analyzer' not in st.session_state:
        st.session_state.precision_analyzer = PrecisionEmotionAnalyzer()
    if 'analysis_mode' not in st.session_state:
        st.session_state.analysis_mode = "정밀 분석 엔진"

def analyze_dream_text(dream_text):
    """고급 꿈 텍스트 분석"""
    if not dream_text:
        return None
    
    # 분석 모드에 따라 분석기 선택
    if st.session_state.analysis_mode == "정밀 분석 엔진":
        analyzer = st.session_state.precision_analyzer
        analysis_result = analyzer.analyze_emotion(dream_text)
        insights = analyzer.get_precision_insights(analysis_result)
        emotion_flow = analysis_result.get('emotion_flow', [])
    else:
        analyzer = st.session_state.advanced_analyzer
        analysis_result = analyzer.analyze_emotion(dream_text)
        insights = analyzer.get_emotion_insights(analysis_result)
        emotion_flow = []
    
    # 기존 형식에 맞게 변환하면서 추가 정보 포함
    return {
        'primary_emotion': analysis_result['primary_emotion'],
        'emotion_intensity': analysis_result['emotion_intensity'],
        'emotion_scores': analysis_result['emotion_scores'],
        'word_count': analysis_result['metadata']['word_count'],
        'char_count': analysis_result['metadata']['text_length'],
        'confidence': analysis_result['confidence'],
        'mixed_emotions': analysis_result['mixed_emotions'],
        'insights': insights,
        'emotion_flow': emotion_flow,
        'analysis_mode': st.session_state.analysis_mode
    }

def main():
    """메인 애플리케이션"""
    init_session_state()
    
    # 헤더
    st.markdown('<h1 class="main-header">🌙 DreamSense</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #7f8c8d;">AI로 보는 꿈 일기장 - 꿈의 내용을 데이터로 분석해 개인의 심리 상태 예측하기</p>', unsafe_allow_html=True)
    
    # 사이드바 - 네비게이션
    st.sidebar.title("📋 메뉴")
    
    # 현재 분석 엔진 표시
    if st.session_state.analysis_mode == "정밀 분석 엔진":
        st.sidebar.success("🎯 정밀 분석 엔진 사용중")
    else:
        st.sidebar.info("⚡ 고급 분석 엔진 사용중")
    
    page = st.sidebar.selectbox(
        "페이지 선택",
        ["꿈 일기 작성", "꿈 분석 대시보드", "데이터 탐색", "설정"]
    )
    
    if page == "꿈 일기 작성":
        dream_input_page()
    elif page == "꿈 분석 대시보드":
        dashboard_page()
    elif page == "데이터 탐색":
        data_exploration_page()
    elif page == "설정":
        settings_page()

def dream_input_page():
    """꿈 일기 입력 페이지"""
    st.markdown('<h2 class="sub-header">✍️ 꿈 일기 작성</h2>', unsafe_allow_html=True)
    
    with st.form("dream_form"):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            dream_date = st.date_input(
                "꿈을 꾼 날짜",
                value=datetime.now().date(),
                help="꿈을 꾼 날짜를 선택하세요"
            )
            
            dream_content = st.text_area(
                "꿈의 내용을 자세히 적어주세요",
                height=200,
                placeholder="어떤 꿈을 꾸셨나요? 기억나는 모든 것을 적어주세요...\n예: 넓은 바다에서 돌고래와 함께 수영하는 꿈을 꾸었다. 물이 매우 맑고 따뜻했다."
            )
            
        with col2:
            st.markdown("### 💡 꿈 기록 팁")
            st.info("""
            **더 정확한 분석을 위해:**
            - 기억나는 감정을 포함해 주세요
            - 등장인물, 장소, 사물을 구체적으로 적어주세요
            - 꿈에서 한 행동들을 설명해 주세요
            - 깨어났을 때의 기분도 적어주세요
            """)
            
            clarity = st.slider(
                "꿈 기억 명료도",
                min_value=1, max_value=10, value=5,
                help="꿈을 얼마나 선명하게 기억하시나요?"
            )
            
            is_lucid = st.checkbox("자각몽이었나요?", help="꿈을 꾸는 동안 꿈이라는 것을 알았나요?")
            is_nightmare = st.checkbox("악몽이었나요?", help="무서웠거나 불쾌한 꿈이었나요?")
            is_recurring = st.checkbox("반복되는 꿈인가요?", help="이전에도 비슷한 꿈을 꾼 적이 있나요?")
        
        submitted = st.form_submit_button("🔍 꿈 분석하기", use_container_width=True)
        
        if submitted and dream_content:
            # 꿈 분석 실행
            analysis = analyze_dream_text(dream_content)
            
            if analysis:
                # 분석 결과 저장
                dream_data = {
                    'date': dream_date.strftime('%Y-%m-%d'),
                    'content': dream_content,
                    'clarity': clarity / 10.0,
                    'is_lucid': is_lucid,
                    'is_nightmare': is_nightmare,
                    'is_recurring': is_recurring,
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    **analysis
                }
                
                st.session_state.dreams_data.append(dream_data)
                
                # 분석 결과 표시
                st.success("✅ 꿈 분석이 완료되었습니다!")
                
                # 기본 메트릭
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "주요 감정",
                        analysis['primary_emotion'],
                        f"강도: {analysis['emotion_intensity']:.1%}"
                    )
                
                with col2:
                    st.metric(
                        "분석 신뢰도",
                        f"{analysis.get('confidence', 0):.1%}",
                        "고급 분석 엔진"
                    )
                
                with col3:
                    st.metric(
                        "텍스트 길이",
                        f"{analysis['word_count']} 단어",
                        f"{analysis['char_count']} 글자"
                    )
                
                with col4:
                    psychological_state = get_psychological_state(analysis['primary_emotion'], analysis['emotion_intensity'])
                    st.metric(
                        "예상 심리 상태",
                        psychological_state
                    )
                
                # 복합 감정 표시
                if analysis.get('mixed_emotions'):
                    st.warning(f"🔄 복합 감정 감지: {', '.join(analysis['mixed_emotions'])}")
                
                # 감정 분포 차트
                if sum(analysis['emotion_scores'].values()) > 0:
                    st.markdown("### 📊 고급 감정 분석 결과")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # 감정 분포 막대 차트
                        fig = px.bar(
                            x=list(analysis['emotion_scores'].keys()),
                            y=list(analysis['emotion_scores'].values()),
                            title="감정 분포 (정규화)",
                            color=list(analysis['emotion_scores'].values()),
                            color_continuous_scale="viridis"
                        )
                        fig.update_layout(
                            xaxis_title="감정",
                            yaxis_title="상대적 강도",
                            showlegend=False
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        # 감정 강도 원형 차트
                        fig_pie = px.pie(
                            values=list(analysis['emotion_scores'].values()),
                            names=list(analysis['emotion_scores'].keys()),
                            title="감정 구성비"
                        )
                        st.plotly_chart(fig_pie, use_container_width=True)
                
                # AI 인사이트
                if analysis.get('insights'):
                    st.markdown("### 🤖 AI 분석 인사이트")
                    for i, insight in enumerate(analysis['insights'], 1):
                        st.info(f"💡 **인사이트 {i}**: {insight}")
        
        elif submitted and not dream_content:
            st.error("꿈의 내용을 입력해 주세요!")

def get_psychological_state(emotion, intensity):
    """감정과 강도를 기반으로 심리 상태 예측"""
    if emotion == '행복' and intensity > 0.7:
        return '행복'
    elif emotion in ['불안', '분노'] and intensity > 0.6:
        return '스트레스'
    elif emotion == '슬픔' and intensity > 0.6:
        return '우울'
    elif emotion == '불안' and intensity > 0.7:
        return '불안'
    elif emotion == '혼란' and intensity > 0.6:
        return '혼란'
    else:
        return '평온'

def dashboard_page():
    """대시보드 페이지"""
    st.markdown('<h2 class="sub-header">📊 꿈 분석 대시보드</h2>', unsafe_allow_html=True)
    
    if not st.session_state.dreams_data:
        st.info("📝 아직 기록된 꿈이 없습니다. '꿈 일기 작성' 페이지에서 첫 번째 꿈을 기록해보세요!")
        
        # 샘플 데이터 생성 버튼
        if st.button("🎲 샘플 데이터로 체험해보기"):
            sample_dreams = st.session_state.generator.generate_user_dreams(
                user_id="demo_user",
                num_dreams=10,
                psychological_pattern="stable"
            )
            
            for dream in sample_dreams:
                analysis = {
                    'primary_emotion': dream['primary_emotion'],
                    'emotion_intensity': dream['emotion_intensity'],
                    'emotion_scores': {dream['primary_emotion']: int(dream['emotion_intensity'] * 3)},
                    'word_count': len(dream['content'].split()),
                    'char_count': len(dream['content'])
                }
                
                dream_data = {
                    'date': dream['date'],
                    'content': dream['content'],
                    'clarity': dream['clarity'],
                    'is_lucid': dream['lucid_dream'],
                    'is_nightmare': dream['nightmare'],
                    'is_recurring': dream['recurring'],
                    'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    **analysis
                }
                
                st.session_state.dreams_data.append(dream_data)
            
            st.success("✅ 10개의 샘플 꿈 데이터가 생성되었습니다!")
            st.rerun()
        
        return
    
    # 데이터프레임 생성
    df = pd.DataFrame(st.session_state.dreams_data)
    df['date'] = pd.to_datetime(df['date'])
    
    # 요약 통계
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("총 꿈 기록", len(df))
    
    with col2:
        avg_clarity = df['clarity'].mean()
        st.metric("평균 명료도", f"{avg_clarity:.1%}")
    
    with col3:
        most_common_emotion = df['primary_emotion'].mode().iloc[0] if len(df) > 0 else "없음"
        st.metric("주요 감정", most_common_emotion)
    
    with col4:
        special_dreams = df[df['is_lucid'] | df['is_nightmare'] | df['is_recurring']].shape[0]
        st.metric("특별한 꿈", f"{special_dreams}개")
    
    # 시각화
    col1, col2 = st.columns(2)
    
    with col1:
        # 감정 분포
        emotion_counts = df['primary_emotion'].value_counts()
        fig_pie = px.pie(
            values=emotion_counts.values,
            names=emotion_counts.index,
            title="감정 분포"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # 시간별 감정 변화
        df_sorted = df.sort_values('date')
        fig_line = px.line(
            df_sorted,
            x='date',
            y='emotion_intensity',
            color='primary_emotion',
            title="시간별 감정 강도 변화"
        )
        st.plotly_chart(fig_line, use_container_width=True)
    
    # 최근 꿈들
    st.markdown("### 📖 최근 꿈 기록들")
    recent_dreams = df.sort_values('created_at', ascending=False).head(5)
    
    for _, dream in recent_dreams.iterrows():
        with st.expander(f"{dream['date'].strftime('%Y-%m-%d')} - {dream['primary_emotion']} ({dream['emotion_intensity']:.1%})"):
            st.write(dream['content'])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"명료도: {dream['clarity']:.1%}")
            with col2:
                if dream['is_lucid']:
                    st.write("🔮 자각몽")
            with col3:
                if dream['is_nightmare']:
                    st.write("👹 악몽")

def data_exploration_page():
    """데이터 탐색 페이지"""
    st.markdown('<h2 class="sub-header">🔍 데이터 탐색</h2>', unsafe_allow_html=True)
    
    if not st.session_state.dreams_data:
        st.info("분석할 데이터가 없습니다. 꿈 일기를 먼저 작성해 주세요!")
        return
    
    df = pd.DataFrame(st.session_state.dreams_data)
    
    # 데이터 테이블
    st.markdown("### 📋 전체 데이터")
    st.dataframe(df, use_container_width=True)
    
    # 기본 통계
    st.markdown("### 📈 기본 통계")
    st.write(df.describe())
    
    # 데이터 내보내기
    if st.button("💾 CSV로 내보내기"):
        csv = df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📁 CSV 파일 다운로드",
            data=csv,
            file_name=f"dream_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

def settings_page():
    """설정 페이지"""
    st.markdown('<h2 class="sub-header">⚙️ 설정</h2>', unsafe_allow_html=True)
    
    # 분석 엔진 선택
    st.markdown("### 🧠 감정 분석 엔진")
    
    current_mode = st.session_state.analysis_mode
    new_mode = st.selectbox(
        "분석 엔진 선택",
        options=["정밀 분석 엔진", "고급 분석 엔진"],
        index=0 if current_mode == "정밀 분석 엔진" else 1,
        help="정밀 분석 엔진: 문장별 분석, N-gram, 시퀀스 패턴 등 고도화된 분석\n고급 분석 엔진: 빠른 분석, 기본 감정 분석"
    )
    
    if new_mode != current_mode:
        st.session_state.analysis_mode = new_mode
        st.success(f"✅ 분석 엔진이 '{new_mode}'로 변경되었습니다!")
        st.rerun()
    
    # 엔진별 특징 설명
    if st.session_state.analysis_mode == "정밀 분석 엔진":
        st.info("""
        🎯 **정밀 분석 엔진 특징**:
        - 문장별 감정 분석
        - N-gram 패턴 인식
        - 시퀀스 패턴 분석
        - 감정 전이 모델
        - 감정 흐름 추적
        - 향상된 신뢰도 계산
        - 복합 감정 정밀 감지
        """)
    else:
        st.info("""
        ⚡ **고급 분석 엔진 특징**:
        - 빠른 분석 속도
        - 키워드 기반 분석
        - 문맥 고려 분석
        - 부정어 처리
        - 강조어 인식
        - 기본 복합 감정 감지
        """)
    
    st.markdown("### 🗑️ 데이터 관리")
    
    if st.session_state.dreams_data:
        st.write(f"현재 {len(st.session_state.dreams_data)}개의 꿈 기록이 있습니다.")
        
        if st.button("🗑️ 모든 데이터 삭제", type="secondary"):
            st.session_state.dreams_data = []
            st.success("모든 데이터가 삭제되었습니다.")
            st.rerun()
    else:
        st.write("저장된 데이터가 없습니다.")
    
    st.markdown("### 📊 성능 비교")
    
    # 성능 비교 테이블
    comparison_data = {
        '기능': [
            '분석 속도', '정확도', '문장별 분석', 'N-gram 분석', 
            '시퀀스 패턴', '감정 흐름', '신뢰도 계산', '복합 감정'
        ],
        '정밀 분석 엔진': [
            '중간', '높음', '✓', '✓', '✓', '✓', '고급', '정밀'
        ],
        '고급 분석 엔진': [
            '빠름', '중간', '✗', '✗', '✗', '✗', '기본', '기본'
        ]
    }
    
    comparison_df = pd.DataFrame(comparison_data)
    st.dataframe(comparison_df, use_container_width=True)
    
    st.markdown("### ℹ️ 앱 정보")
    st.info("""
    **DreamSense v0.2.0** 🆕
    
    정밀 AI 기반 꿈 분석 도구입니다.
    
    **새로운 기능**:
    - 🎯 정밀 감정 분석 엔진
    - 📈 문장별 감정 흐름 분석
    - 🔍 N-gram 패턴 인식
    - 🌊 시퀀스 패턴 분석
    - 🧠 감정 전이 모델
    - ✨ 향상된 인사이트
    
    **기존 기능**:
    - 꿈 내용 텍스트 분석
    - 감정 상태 분류
    - 시간별 패턴 분석
    - 개인화된 인사이트 제공
    
    ⚠️ **면책 조항**: 이 앱은 교육 및 연구 목적으로 만들어졌습니다. 
    의학적 진단이나 치료를 대체하지 않습니다.
    """)

if __name__ == "__main__":
    main()
