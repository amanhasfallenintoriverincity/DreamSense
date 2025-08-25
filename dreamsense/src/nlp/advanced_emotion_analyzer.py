"""
고급 감정 분석기

다양한 NLP 기법을 사용하여 더 정확한 감정 분석을 수행합니다.
- 가중치 기반 키워드 분석
- 문맥 고려 감정 분석
- 감정 강도 계산 개선
- 복합 감정 감지
"""

import re
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import math

class AdvancedEmotionAnalyzer:
    """고급 감정 분석기"""
    
    def __init__(self):
        """분석기 초기화"""
        self.emotion_lexicon = self._build_emotion_lexicon()
        self.negation_words = ['안', '못', '없다', '아니다', '말다', '아니', '부정']
        self.intensifiers = {
            '매우': 1.5, '정말': 1.4, '너무': 1.3, '아주': 1.3, '굉장히': 1.4,
            '엄청': 1.3, '완전': 1.5, '정말로': 1.4, '무척': 1.2, '꽤': 1.1,
            '조금': 0.7, '약간': 0.6, '살짝': 0.5, '좀': 0.8, '그냥': 0.9
        }
        self.context_patterns = self._build_context_patterns()
    
    def _build_emotion_lexicon(self) -> Dict[str, Dict[str, float]]:
        """감정 어휘 사전 구축 (가중치 포함)"""
        return {
            '행복': {
                # 강한 긍정 (높은 가중치)
                '행복하다': 2.0, '기쁘다': 1.8, '즐겁다': 1.7, '신나다': 1.6,
                '웃다': 1.5, '사랑하다': 2.0, '좋아하다': 1.4, '만족하다': 1.3,
                # 중간 긍정
                '밝다': 1.2, '따뜻하다': 1.1, '편안하다': 1.0, '달콤하다': 1.2,
                '부드럽다': 1.0, '포근하다': 1.1, '아름답다': 1.3, '예쁘다': 1.2,
                # 약한 긍정
                '괜찮다': 0.8, '나쁘지않다': 0.6, '그럭저럭': 0.5,
                # 환경/상황
                '따스하다': 1.1, '포근하다': 1.2, '달빛': 0.8, '햇살': 1.3
            },
            '불안': {
                # 강한 불안
                '불안하다': 2.0, '두렵다': 1.9, '무서워하다': 1.8, '떨리다': 1.7,
                '초조하다': 1.6, '걱정되다': 1.5, '긴장하다': 1.4, '당황하다': 1.5,
                '공포': 2.0, '무섭다': 1.8, '경악하다': 1.9, '벌벌떨다': 1.8,
                # 중간 불안
                '답답하다': 1.2, '조급하다': 1.1, '불편하다': 1.0, '어색하다': 0.9,
                '혼란스럽다': 1.2, '어지럽다': 1.1, '멍하다': 0.8, '불길하다': 1.4,
                # 관련 행동/상황
                '쫓기다': 1.6, '도망가다': 1.5, '숨다': 1.3, '피하다': 1.2,
                '발소리': 1.3, '어둠': 1.4, '그림자': 1.2, '낡은': 1.1,
                # 신체 반응
                '심장이뛰다': 1.6, '땀을흘리다': 1.3, '숨이막히다': 1.7,
                '비명을지르다': 1.8, '목소리가나오지않다': 1.6, '다리가움직이지않다': 1.5,
                # 감각적 표현
                '차가운': 1.3, '끝없이': 1.2, '혼자': 1.1, '아무도없다': 1.3
            },
            '슬픔': {
                # 강한 슬픔
                '슬프다': 2.0, '우울하다': 1.9, '비참하다': 1.8, '절망하다': 1.9,
                '눈물나다': 1.7, '울다': 1.6, '외롭다': 1.5, '쓸쓸하다': 1.4,
                # 중간 슬픔
                '아프다': 1.2, '힘들다': 1.3, '지치다': 1.1, '피곤하다': 1.0,
                '그립다': 1.2, '안타깝다': 1.1, '아쉽다': 0.9,
                # 관련 상황
                '헤어지다': 1.4, '잃다': 1.3, '떠나다': 1.2, '사라지다': 1.3
            },
            '분노': {
                # 강한 분노
                '화나다': 2.0, '분하다': 1.8, '열받다': 1.7, '짜증나다': 1.6,
                '억울하다': 1.5, '속상하다': 1.4, '미치다': 1.6, '빡치다': 1.7,
                # 중간 분노
                '약올리다': 1.2, '기분나쁘다': 1.1, '불쾌하다': 1.2, '신경쓰이다': 1.0,
                '성가시다': 1.1, '귀찮다': 1.0,
                # 관련 행동
                '때리다': 1.5, '싸우다': 1.6, '소리지르다': 1.4, '부수다': 1.3
            },
            '평온': {
                # 강한 평온
                '평화롭다': 2.0, '고요하다': 1.8, '차분하다': 1.7, '안정되다': 1.6,
                '여유롭다': 1.5, '편안하다': 1.4, '조용하다': 1.3, '침착하다': 1.5,
                # 중간 평온
                '느긋하다': 1.2, '자연스럽다': 1.1, '부드럽다': 1.0, '온화하다': 1.2,
                '순수하다': 1.1, '맑다': 1.3, '깨끗하다': 1.2,
                # 관련 상황
                '쉬다': 1.1, '잠들다': 1.2, '명상하다': 1.5, '걷다': 1.0
            },
            '혼란': {
                # 강한 혼란
                '혼란스럽다': 2.0, '어리둥절하다': 1.8, '당황하다': 1.6, '헷갈리다': 1.5,
                '복잡하다': 1.4, '어지럽다': 1.3, '이상하다': 1.2, '신기하다': 1.1,
                # 중간 혼란
                '애매하다': 1.0, '모호하다': 1.1, '막막하다': 1.2, '답답하다': 1.0,
                '궁금하다': 0.8, '의문스럽다': 1.0,
                # 관련 상황
                '길을잃다': 1.5, '모르다': 1.1, '찾다': 1.0, '헤매다': 1.4
            }
        }
    
    def _build_context_patterns(self) -> Dict[str, List[str]]:
        """문맥 패턴 구축"""
        return {
            '긍정_강화': [
                r'정말.*?좋', r'너무.*?행복', r'완전.*?기쁘', r'아주.*?즐거',
                r'매우.*?만족', r'굉장히.*?사랑'
            ],
            '부정_강화': [
                r'너무.*?무서', r'정말.*?슬프', r'완전.*?화', r'아주.*?불안',
                r'매우.*?우울', r'굉장히.*?두려'
            ],
            '부정_약화': [
                r'조금.*?좋', r'약간.*?행복', r'살짝.*?기쁘', r'좀.*?즐거'
            ],
            '복합_감정': [
                r'기쁘.*?슬프', r'행복.*?불안', r'좋.*?무서', r'사랑.*?화'
            ]
        }
    
    def analyze_emotion(self, text: str) -> Dict[str, any]:
        """고급 감정 분석 수행"""
        if not text:
            return self._default_result()
        
        # 무의미한 입력 검사
        if self._is_nonsensical_input(text):
            return self._nonsensical_result(text)
        
        # 텍스트 전처리
        cleaned_text = self._preprocess_text(text)
        
        # 기본 감정 점수 계산
        emotion_scores = self._calculate_base_scores(cleaned_text)
        
        # 문맥 고려 조정
        emotion_scores = self._apply_context_adjustments(cleaned_text, emotion_scores)
        
        # 부정어 처리
        emotion_scores = self._handle_negation(cleaned_text, emotion_scores)
        
        # 강조어 처리
        emotion_scores = self._apply_intensifiers(cleaned_text, emotion_scores)
        
        # 복합 감정 감지
        mixed_emotions = self._detect_mixed_emotions(cleaned_text, emotion_scores)
        
        # 최종 결과 계산
        return self._calculate_final_result(emotion_scores, mixed_emotions, text)
    
    def _preprocess_text(self, text: str) -> str:
        """텍스트 전처리"""
        # 특수문자 제거 및 소문자 변환
        text = re.sub(r'[^\w\s]', ' ', text)
        text = text.lower().strip()
        # 여러 공백을 하나로
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def _calculate_base_scores(self, text: str) -> Dict[str, float]:
        """기본 감정 점수 계산"""
        scores = defaultdict(float)
        words = text.split()
        
        for emotion, lexicon in self.emotion_lexicon.items():
            for word, weight in lexicon.items():
                # 정확한 단어 매칭
                if word in text:
                    count = text.count(word)
                    scores[emotion] += count * weight
                
                # 부분 매칭 (어근 기반)
                word_root = word.replace('하다', '').replace('되다', '')
                if len(word_root) > 2 and word_root in text:
                    count = text.count(word_root)
                    scores[emotion] += count * weight * 0.8  # 부분 매칭은 가중치 감소
        
        return dict(scores)
    
    def _apply_context_adjustments(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """문맥 기반 조정"""
        adjusted_scores = scores.copy()
        
        for pattern_type, patterns in self.context_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    if pattern_type == '긍정_강화':
                        adjusted_scores['행복'] = adjusted_scores.get('행복', 0) * 1.3
                        adjusted_scores['평온'] = adjusted_scores.get('평온', 0) * 1.2
                    elif pattern_type == '부정_강화':
                        for neg_emotion in ['불안', '슬픔', '분노']:
                            adjusted_scores[neg_emotion] = adjusted_scores.get(neg_emotion, 0) * 1.3
                    elif pattern_type == '부정_약화':
                        for emotion in adjusted_scores:
                            adjusted_scores[emotion] *= 0.8
                    elif pattern_type == '복합_감정':
                        # 복합 감정이 감지되면 혼란 점수 증가
                        adjusted_scores['혼란'] = adjusted_scores.get('혼란', 0) + 1.0
        
        return adjusted_scores
    
    def _handle_negation(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """부정어 처리"""
        words = text.split()
        adjusted_scores = scores.copy()
        
        for i, word in enumerate(words):
            if word in self.negation_words:
                # 부정어 다음 2-3단어 내의 감정어 효과 반전
                for j in range(i+1, min(i+4, len(words))):
                    next_word = words[j]
                    for emotion, lexicon in self.emotion_lexicon.items():
                        if next_word in ' '.join(lexicon.keys()):
                            # 긍정 감정은 감소, 부정 감정은 증가
                            if emotion in ['행복', '평온']:
                                adjusted_scores[emotion] = adjusted_scores.get(emotion, 0) * 0.5
                            else:
                                adjusted_scores[emotion] = adjusted_scores.get(emotion, 0) * 1.2
        
        return adjusted_scores
    
    def _apply_intensifiers(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """강조어/완화어 처리"""
        adjusted_scores = scores.copy()
        
        for intensifier, multiplier in self.intensifiers.items():
            if intensifier in text:
                for emotion in adjusted_scores:
                    adjusted_scores[emotion] *= multiplier
        
        return adjusted_scores
    
    def _detect_mixed_emotions(self, text: str, scores: Dict[str, float]) -> List[str]:
        """복합 감정 감지"""
        mixed_emotions = []
        significant_emotions = [emotion for emotion, score in scores.items() if score > 0.5]
        
        if len(significant_emotions) >= 2:
            # 서로 상반된 감정이 동시에 나타나는 경우
            if ('행복' in significant_emotions and any(neg in significant_emotions for neg in ['슬픔', '불안'])):
                mixed_emotions.append('복합감정: 기쁨-슬픔')
            if ('평온' in significant_emotions and '불안' in significant_emotions):
                mixed_emotions.append('복합감정: 평온-불안')
            if ('사랑' in text and '화' in text):
                mixed_emotions.append('복합감정: 사랑-분노')
        
        return mixed_emotions
    
    def _calculate_final_result(self, scores: Dict[str, float], mixed_emotions: List[str], original_text: str) -> Dict[str, any]:
        """최종 결과 계산"""
        if not scores or sum(scores.values()) == 0:
            return self._default_result()
        
        # 점수 정규화
        total_score = sum(scores.values())
        normalized_scores = {emotion: score/total_score for emotion, score in scores.items()}
        
        # 주요 감정 결정 (개선된 방식)
        primary_emotion = max(normalized_scores, key=normalized_scores.get)
        primary_score = normalized_scores[primary_emotion]
        
        # 감정 강도 계산 (0~1 범위로 정규화)
        emotion_intensity = min(primary_score * 2, 1.0)  # 2배해서 1을 넘지 않도록
        
        # 신뢰도 계산
        confidence = self._calculate_confidence(scores, original_text)
        
        # 추가 메타데이터
        metadata = {
            'text_length': len(original_text),
            'word_count': len(original_text.split()),
            'emotional_complexity': len([s for s in scores.values() if s > 0.1]),
            'mixed_emotions': mixed_emotions,
            'confidence': confidence
        }
        
        return {
            'primary_emotion': primary_emotion,
            'emotion_intensity': emotion_intensity,
            'emotion_scores': dict(normalized_scores),
            'raw_scores': scores,
            'confidence': confidence,
            'mixed_emotions': mixed_emotions,
            'metadata': metadata
        }
    
    def _calculate_confidence(self, scores: Dict[str, float], text: str) -> float:
        """분석 신뢰도 계산"""
        if not scores:
            return 0.0
        
        # 요소별 신뢰도 계산
        score_distribution = sum(scores.values())
        text_length_factor = min(len(text) / 100, 1.0)  # 텍스트가 길수록 신뢰도 증가
        emotion_clarity = max(scores.values()) / sum(scores.values()) if sum(scores.values()) > 0 else 0
        
        # 종합 신뢰도 (0~1)
        confidence = (score_distribution * 0.4 + text_length_factor * 0.3 + emotion_clarity * 0.3)
        return min(confidence, 1.0)
    
    def _default_result(self) -> Dict[str, any]:
        """기본 결과 반환"""
        return {
            'primary_emotion': '평온',
            'emotion_intensity': 0.5,
            'emotion_scores': {'평온': 1.0},
            'raw_scores': {},
            'confidence': 0.3,
            'mixed_emotions': [],
            'metadata': {
                'text_length': 0,
                'word_count': 0,
                'emotional_complexity': 0,
                'mixed_emotions': [],
                'confidence': 0.3
            }
        }

    def get_emotion_insights(self, analysis_result: Dict[str, any]) -> List[str]:
        """감정 분석 결과에 대한 인사이트 제공"""
        insights = []
        
        emotion = analysis_result['primary_emotion']
        intensity = analysis_result['emotion_intensity']
        confidence = analysis_result['confidence']
        mixed = analysis_result['mixed_emotions']
        
        # 특수 감정 타입 처리
        if emotion == '무의미한 입력':
            insights.append("🔍 입력된 텍스트가 분석하기 어려운 형태입니다.")
            insights.append("💡 더 구체적이고 의미 있는 내용을 입력해 주세요.")
            return insights
        elif emotion == '알 수 없음':
            insights.append("❓ 감정을 분석할 수 있는 내용이 부족합니다.")
            insights.append("📖 더 자세한 내용을 추가해 주시면 정확한 분석이 가능합니다.")
            return insights
        
        # 감정 강도에 따른 인사이트
        if intensity > 0.8:
            insights.append(f"매우 강한 {emotion} 감정이 감지되었습니다.")
        elif intensity > 0.6:
            insights.append(f"뚜렷한 {emotion} 감정이 나타납니다.")
        elif intensity > 0.4:
            insights.append(f"중간 정도의 {emotion} 감정이 있습니다.")
        else:
            insights.append(f"약한 {emotion} 감정이 감지됩니다.")
        
        # 신뢰도에 따른 코멘트
        if confidence > 0.8:
            insights.append("분석 결과가 매우 신뢰할 만합니다.")
        elif confidence > 0.6:
            insights.append("분석 결과가 신뢰할 만합니다.")
        elif confidence > 0.4:
            insights.append("분석 결과에 어느 정도 신뢰도가 있습니다.")
        else:
            insights.append("더 많은 정보가 있으면 더 정확한 분석이 가능합니다.")
        
        # 복합 감정 처리
        if mixed:
            insights.append(f"복잡한 감정 상태를 보이고 있습니다: {', '.join(mixed)}")
        
        # 감정별 특화 인사이트
        if emotion == '불안' and intensity > 0.7:
            insights.append("높은 수준의 불안이 감지됩니다. 휴식이나 안정을 취하는 것이 도움될 수 있습니다.")
        elif emotion == '행복' and intensity > 0.7:
            insights.append("매우 긍정적인 감정 상태입니다. 이러한 기분을 유지하려 노력해보세요.")
        elif emotion == '슬픔' and intensity > 0.7:
            insights.append("깊은 슬픔이 느껴집니다. 자신의 감정을 인정하고 필요시 도움을 요청하세요.")
        
        return insights
    
    def _is_nonsensical_input(self, text: str) -> bool:
        """무의미한 입력인지 판단 (Advanced Analyzer version)"""
        cleaned = text.strip()
        
        # 빈 문자열이나 공백만 있는 경우
        if not cleaned:
            return True
        
        # 너무 짧으면서 의미 있는 한글이 없는 경우
        if len(cleaned) <= 3 and not any(ord(char) >= 0xAC00 and ord(char) <= 0xD7A3 for char in cleaned):
            return True
        
        # 반복되는 같은 문자나 패턴
        if len(set(cleaned)) == 1 and len(cleaned) > 2:
            return True
        
        # 숫자만으로 구성된 경우
        if cleaned.isdigit():
            return True
        
        # 특수문자만으로 구성된 경우
        if all(not char.isalnum() for char in cleaned):
            return True
        
        # 무의미한 영문 반복 (예: "eewfafefweafwefwe")
        if len(cleaned) > 5 and cleaned.isascii():
            vowels = set('aeiouAEIOU')
            consonants = set('bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ')
            
            if all(char in vowels or char in consonants for char in cleaned if char.isalpha()):
                # 무작위 문자열 판단
                for i in range(len(cleaned) - 2):
                    pattern = cleaned[i:i+3]
                    if cleaned.count(pattern) >= 2:
                        return True
        
        return False
    
    def _nonsensical_result(self, text: str) -> Dict[str, any]:
        """무의미한 입력에 대한 결과 (Advanced Analyzer version)"""
        return {
            'primary_emotion': '무의미한 입력',
            'emotion_intensity': 0.0,
            'emotion_scores': {'무의미한 입력': 1.0},
            'raw_scores': {},
            'confidence': 0.0,
            'mixed_emotions': [],
            'metadata': {
                'word_count': len(text.split()),
                'text_length': len(text)
            }
        }
    
    def _default_result(self) -> Dict[str, any]:
        """기본 결과 - 감정을 감지할 수 없는 경우"""
        return {
            'primary_emotion': '알 수 없음',
            'emotion_intensity': 0.0,
            'emotion_scores': {'알 수 없음': 1.0},
            'raw_scores': {},
            'confidence': 0.0,
            'mixed_emotions': [],
            'metadata': {
                'word_count': 0,
                'text_length': 0
            }
        }
