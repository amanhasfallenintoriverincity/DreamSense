"""
정밀 감정 분석기

기존 고급 분석기를 더욱 정확하게 개선한 버전입니다.
- 문장 단위 감정 분석
- 시퀀스 패턴 인식
- 감정 전이 모델
- N-gram 기반 분석
- 가중치 학습 알고리즘
"""

import re
from typing import Dict, List, Tuple, Optional
from collections import defaultdict, Counter
import math
import numpy as np

class PrecisionEmotionAnalyzer:
    """정밀 감정 분석기"""
    
    def __init__(self):
        """분석기 초기화"""
        self.emotion_lexicon = self._build_enhanced_lexicon()
        self.negation_words = ['안', '못', '없다', '아니다', '말다', '아니', '부정', '전혀', '결코']
        self.intensifiers = self._build_intensifiers()
        self.context_patterns = self._build_context_patterns()
        self.sequence_patterns = self._build_sequence_patterns()
        self.emotion_transitions = self._build_emotion_transitions()
        self.ngram_patterns = self._build_ngram_patterns()
    
    def _build_enhanced_lexicon(self) -> Dict[str, Dict[str, float]]:
        """향상된 감정 어휘 사전"""
        return {
            '행복': {
                # 직접적 표현 (가중치 높음)
                '행복하다': 2.5, '기쁘다': 2.3, '즐겁다': 2.1, '신나다': 2.0,
                '웃다': 1.8, '사랑하다': 2.5, '좋아하다': 1.6, '만족하다': 1.5,
                '흐뭇하다': 1.7, '뿌듯하다': 1.8, '감격하다': 2.0, '환희': 2.3,
                # 간접적 표현
                '밝다': 1.3, '따뜻하다': 1.2, '포근하다': 1.4, '달콤하다': 1.3,
                '부드럽다': 1.1, '아름답다': 1.4, '예쁘다': 1.3, '멋지다': 1.3,
                # 환경적 표현
                '햇살': 1.2, '꽃': 1.1, '웃음소리': 1.5, '축제': 1.6,
                # 복합 표현
                '마음이따뜻하다': 1.8, '기분이좋다': 1.7, '가슴이설레다': 1.9
            },
            '불안': {
                # 직접적 표현
                '불안하다': 2.5, '두렵다': 2.4, '무서워하다': 2.3, '떨리다': 2.1,
                '초조하다': 2.0, '걱정되다': 1.8, '긴장하다': 1.7, '당황하다': 1.8,
                '공포': 2.5, '무섭다': 2.3, '경악하다': 2.4, '벌벌떨다': 2.2,
                '겁나다': 2.0, '오싹하다': 2.1, '섬뜩하다': 2.3, '소름끼치다': 2.2,
                # 신체 반응
                '심장이뛰다': 2.0, '땀을흘리다': 1.7, '숨이막히다': 2.1,
                '비명을지르다': 2.3, '목소리가나오지않다': 2.0, '다리가움직이지않다': 1.9,
                '손이떨리다': 1.8, '식은땀': 1.7, '간담이서늘하다': 2.1,
                # 환경적 표현
                '발소리': 1.4, '어둠': 1.6, '그림자': 1.3, '낡은': 1.2,
                '차가운': 1.4, '끝없이': 1.3, '혼자': 1.2, '아무도없다': 1.4,
                '고요함': 1.1, '적막': 1.3, '침묵': 1.2, '정적': 1.2,
                # 행동 표현
                '쫓기다': 1.8, '도망가다': 1.7, '숨다': 1.5, '피하다': 1.4,
                '주저하다': 1.3, '망설이다': 1.2, '움츠러들다': 1.5,
                # 복합 표현
                '식은땀이흐르다': 1.9, '간이떨어지다': 2.0, '진땀을빼다': 1.8,
                '가슴이두근거리다': 1.8, '등골이오싹하다': 2.1
            },
            '슬픔': {
                # 직접적 표현
                '슬프다': 2.5, '우울하다': 2.4, '비참하다': 2.3, '절망하다': 2.4,
                '눈물나다': 2.1, '울다': 2.0, '외롭다': 1.9, '쓸쓸하다': 1.8,
                '서글프다': 2.0, '처량하다': 1.9, '애처롭다': 1.8, '가엾다': 1.7,
                # 신체 반응
                '가슴이아프다': 2.0, '마음이무겁다': 1.8, '한숨을쉬다': 1.6,
                '목이메다': 1.9, '눈물이고이다': 2.0,
                # 환경적 표현
                '비': 1.2, '구름': 1.1, '겨울': 1.2, '황혼': 1.3,
                # 상황적 표현
                '헤어지다': 1.7, '잃다': 1.6, '떠나다': 1.5, '사라지다': 1.6,
                '그리워하다': 1.8, '그립다': 1.7, '그리움': 1.8,
                # 복합 표현
                '마음이아프다': 2.0, '가슴이먹먹하다': 1.9, '눈물이핑돌다': 2.0
            },
            '분노': {
                # 직접적 표현
                '화나다': 2.5, '분하다': 2.3, '열받다': 2.2, '짜증나다': 2.0,
                '억울하다': 1.9, '속상하다': 1.7, '미치다': 2.1, '빡치다': 2.2,
                '격분하다': 2.4, '분개하다': 2.3, '격노하다': 2.5,
                # 신체 반응
                '혈관이터지다': 2.2, '머리끝이서다': 2.1, '이를갈다': 2.0,
                '주먹을쥐다': 1.8, '얼굴이빨갛다': 1.7,
                # 행동 표현
                '때리다': 1.8, '싸우다': 1.9, '소리지르다': 1.7, '부수다': 1.6,
                '던지다': 1.5, '찢다': 1.6, '박살내다': 1.8,
                # 복합 표현
                '피가거꾸로솟다': 2.3, '화가치밀어오르다': 2.2, '속이뒤틀리다': 2.0
            },
            '평온': {
                # 직접적 표현
                '평화롭다': 2.5, '고요하다': 2.2, '차분하다': 2.1, '안정되다': 2.0,
                '여유롭다': 1.9, '편안하다': 1.8, '조용하다': 1.6, '침착하다': 1.9,
                '평정하다': 2.0, '담담하다': 1.8, '의연하다': 1.9,
                # 환경적 표현
                '바람': 1.2, '하늘': 1.1, '구름': 1.0, '바다': 1.3,
                '자연': 1.4, '숲': 1.3, '새소리': 1.2,
                # 행동 표현
                '쉬다': 1.3, '잠들다': 1.4, '명상하다': 1.8, '걷다': 1.1,
                '앉다': 1.0, '바라보다': 1.1, '깊게숨쉬다': 1.5,
                # 복합 표현
                '마음이평화롭다': 2.2, '마음이놓이다': 1.8, '안도의한숨': 1.7
            },
            '혼란': {
                # 직접적 표현
                '혼란스럽다': 2.5, '어리둥절하다': 2.3, '당황하다': 2.0, '헷갈리다': 1.9,
                '복잡하다': 1.7, '어지럽다': 1.6, '이상하다': 1.4, '신기하다': 1.2,
                '황당하다': 1.8, '어이없다': 1.7, '기가막히다': 1.8,
                # 인지적 표현
                '모르다': 1.3, '알수없다': 1.5, '이해할수없다': 1.7,
                '의문스럽다': 1.4, '궁금하다': 1.1, '미스터리': 1.6,
                # 행동 표현
                '길을잃다': 1.8, '헤매다': 1.7, '찾다': 1.2, '뒤섞이다': 1.5,
                # 복합 표현
                '머리가복잡하다': 1.9, '정신이없다': 1.8, '갈피를잡을수없다': 2.0
            }
        }
    
    def _build_intensifiers(self) -> Dict[str, float]:
        """강화/완화 표현"""
        return {
            # 강화
            '매우': 1.6, '정말': 1.5, '너무': 1.4, '아주': 1.4, '굉장히': 1.5,
            '엄청': 1.4, '완전': 1.6, '정말로': 1.5, '무척': 1.3, '꽤': 1.2,
            '극도로': 1.8, '극히': 1.7, '대단히': 1.5, '몹시': 1.4, '심히': 1.4,
            '한껏': 1.3, '마구': 1.4, '몹씨': 1.4, '지독히': 1.5,
            # 완화
            '조금': 0.7, '약간': 0.6, '살짝': 0.5, '좀': 0.8, '그냥': 0.9,
            '다소': 0.8, '어느정도': 0.8, '그럭저럭': 0.7, '적당히': 0.8,
            # 중성
            '그냥': 0.9, '그저': 0.9, '단지': 0.9
        }
    
    def _build_context_patterns(self) -> Dict[str, List[str]]:
        """문맥 패턴 확장"""
        return {
            '긍정_강화': [
                r'정말.*?좋', r'너무.*?행복', r'완전.*?기쁘', r'아주.*?즐거',
                r'매우.*?만족', r'굉장히.*?사랑', r'엄청.*?좋아', r'무척.*?기쁘',
                r'대단히.*?만족', r'극도로.*?행복'
            ],
            '부정_강화': [
                r'너무.*?무서', r'정말.*?슬프', r'완전.*?화', r'아주.*?불안',
                r'매우.*?우울', r'굉장히.*?두려', r'엄청.*?무서', r'극도로.*?불안',
                r'지독히.*?슬프', r'몹시.*?화'
            ],
            '부정_약화': [
                r'조금.*?좋', r'약간.*?행복', r'살짝.*?기쁘', r'좀.*?즐거',
                r'다소.*?좋', r'어느정도.*?만족'
            ],
            '복합_감정': [
                r'기쁘.*?슬프', r'행복.*?불안', r'좋.*?무서', r'사랑.*?화',
                r'웃.*?울', r'즐겁.*?두려', r'만족.*?걱정'
            ],
            '감정_전환': [
                r'하지만.*?', r'그런데.*?', r'그러나.*?', r'그렇지만.*?',
                r'갑자기.*?', r'순간.*?', r'문득.*?', r'이때.*?'
            ]
        }
    
    def _build_sequence_patterns(self) -> Dict[str, List[Tuple[str, float]]]:
        """시퀀스 패턴 분석"""
        return {
            '불안_시퀀스': [
                ('어둠', 1.2), ('발소리', 1.4), ('뒤돌아보다', 1.3), ('아무도없다', 1.5),
                ('점점가까워지다', 1.6), ('도망가다', 1.7), ('움직이지않다', 1.8)
            ],
            '행복_시퀀스': [
                ('웃다', 1.3), ('기쁘다', 1.5), ('뛰어가다', 1.2), ('안아주다', 1.4),
                ('함께하다', 1.3), ('노래하다', 1.2)
            ],
            '슬픔_시퀀스': [
                ('헤어지다', 1.4), ('돌아보다', 1.2), ('눈물나다', 1.6), ('혼자남다', 1.5),
                ('그리워하다', 1.4), ('한숨쉬다', 1.3)
            ]
        }
    
    def _build_emotion_transitions(self) -> Dict[str, Dict[str, float]]:
        """감정 전이 확률"""
        return {
            '행복': {'슬픔': 0.3, '불안': 0.2, '평온': 0.4, '혼란': 0.1},
            '불안': {'공포': 0.4, '슬픔': 0.3, '분노': 0.2, '혼란': 0.1},
            '슬픔': {'불안': 0.3, '평온': 0.2, '분노': 0.2, '절망': 0.3},
            '분노': {'불안': 0.2, '슬픔': 0.2, '평온': 0.3, '혼란': 0.3},
            '평온': {'행복': 0.3, '슬픔': 0.2, '불안': 0.2, '혼란': 0.3},
            '혼란': {'불안': 0.4, '분노': 0.2, '슬픔': 0.2, '평온': 0.2}
        }
    
    def _build_ngram_patterns(self) -> Dict[str, Dict[str, float]]:
        """N-gram 패턴"""
        return {
            'bigrams': {
                '심장이 뛰다': ('불안', 2.0),
                '눈물이 나다': ('슬픔', 2.0),
                '기분이 좋다': ('행복', 1.8),
                '화가 나다': ('분노', 2.0),
                '마음이 편하다': ('평온', 1.8),
                '머리가 복잡하다': ('혼란', 1.8)
            },
            'trigrams': {
                '가슴이 두근 거리다': ('불안', 2.1),
                '눈물이 핑 돌다': ('슬픔', 2.1),
                '기분이 매우 좋다': ('행복', 2.2),
                '화가 치밀어 오르다': ('분노', 2.2),
                '마음이 평화롭다': ('평온', 2.1),
                '정신이 하나도 없다': ('혼란', 2.0)
            }
        }
    
    def analyze_emotion(self, text: str) -> Dict[str, any]:
        """정밀 감정 분석 수행"""
        if not text:
            return self._default_result()
        
        # 무의미한 입력 검사
        if self._is_nonsensical_input(text):
            return self._nonsensical_result(text)
        
        # 1. 텍스트 전처리
        cleaned_text = self._preprocess_text(text)
        sentences = self._split_sentences(text)
        
        # 2. 다층 분석
        base_scores = self._calculate_base_scores(cleaned_text)
        sentence_scores = self._analyze_sentences(sentences)
        ngram_scores = self._analyze_ngrams(cleaned_text)
        sequence_scores = self._analyze_sequences(cleaned_text)
        
        # 3. 점수 통합
        integrated_scores = self._integrate_scores(
            base_scores, sentence_scores, ngram_scores, sequence_scores
        )
        
        # 4. 고급 조정
        adjusted_scores = self._apply_advanced_adjustments(cleaned_text, integrated_scores)
        
        # 5. 감정 전이 분석
        transition_adjusted = self._apply_emotion_transitions(sentences, adjusted_scores)
        
        # 6. 최종 결과 계산
        return self._calculate_precision_result(transition_adjusted, text, sentences)
    
    def _preprocess_text(self, text: str) -> str:
        """향상된 텍스트 전처리"""
        # 특수문자 정규화
        text = re.sub(r'[^\w\s,.!?]', ' ', text)
        text = text.lower().strip()
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def _split_sentences(self, text: str) -> List[str]:
        """문장 분리"""
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _analyze_sentences(self, sentences: List[str]) -> Dict[str, float]:
        """문장별 감정 분석"""
        sentence_emotions = defaultdict(list)
        
        for sentence in sentences:
            sentence_score = self._calculate_base_scores(sentence)
            if sentence_score:
                primary_emotion = max(sentence_score, key=sentence_score.get)
                sentence_emotions[primary_emotion].append(sentence_score[primary_emotion])
        
        # 문장별 점수 평균화
        averaged_scores = {}
        for emotion, scores in sentence_emotions.items():
            averaged_scores[emotion] = np.mean(scores) if scores else 0
        
        return averaged_scores
    
    def _analyze_ngrams(self, text: str) -> Dict[str, float]:
        """N-gram 분석"""
        scores = defaultdict(float)
        
        # Bigram 분석
        for bigram, (emotion, weight) in self.ngram_patterns['bigrams'].items():
            if bigram in text:
                scores[emotion] += weight
        
        # Trigram 분석
        for trigram, (emotion, weight) in self.ngram_patterns['trigrams'].items():
            if trigram in text:
                scores[emotion] += weight * 1.2  # trigram에 더 높은 가중치
        
        return dict(scores)
    
    def _analyze_sequences(self, text: str) -> Dict[str, float]:
        """시퀀스 패턴 분석"""
        scores = defaultdict(float)
        
        for emotion, sequence in self.sequence_patterns.items():
            sequence_score = 0
            matched_count = 0
            
            for i, (pattern, weight) in enumerate(sequence):
                if pattern in text:
                    # 순서 가중치 적용 (뒤에 나올수록 높은 가중치)
                    position_weight = 1 + (i * 0.1)
                    sequence_score += weight * position_weight
                    matched_count += 1
            
            if matched_count > 0:
                # 시퀀스 완성도에 따른 보너스
                completion_bonus = matched_count / len(sequence)
                final_score = sequence_score * (1 + completion_bonus)
                emotion_name = emotion.split('_')[0]  # '불안_시퀀스' -> '불안'
                scores[emotion_name] += final_score
        
        return dict(scores)
    
    def _integrate_scores(self, base: Dict, sentence: Dict, ngram: Dict, sequence: Dict) -> Dict[str, float]:
        """다층 점수 통합"""
        integrated = defaultdict(float)
        
        # 가중치 설정
        weights = {'base': 0.4, 'sentence': 0.2, 'ngram': 0.25, 'sequence': 0.15}
        
        all_emotions = set()
        for score_dict in [base, sentence, ngram, sequence]:
            all_emotions.update(score_dict.keys())
        
        for emotion in all_emotions:
            integrated[emotion] = (
                base.get(emotion, 0) * weights['base'] +
                sentence.get(emotion, 0) * weights['sentence'] +
                ngram.get(emotion, 0) * weights['ngram'] +
                sequence.get(emotion, 0) * weights['sequence']
            )
        
        return dict(integrated)
    
    def _apply_advanced_adjustments(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """고급 조정 적용"""
        adjusted = scores.copy()
        
        # 기존 조정 메서드들 적용
        adjusted = self._apply_context_adjustments(text, adjusted)
        adjusted = self._handle_negation(text, adjusted)
        adjusted = self._apply_intensifiers(text, adjusted)
        
        # 추가 조정: 감정 일관성 검사
        adjusted = self._apply_consistency_check(adjusted)
        
        return adjusted
    
    def _apply_consistency_check(self, scores: Dict[str, float]) -> Dict[str, float]:
        """감정 일관성 검사"""
        if not scores:
            return scores
        
        adjusted = scores.copy()
        max_emotion = max(scores, key=scores.get)
        max_score = scores[max_emotion]
        
        # 상충하는 감정들 간의 조정
        conflicts = {
            '행복': ['슬픔', '분노'],
            '평온': ['불안', '분노'],
            '슬픔': ['행복'],
            '불안': ['평온', '행복'],
            '분노': ['행복', '평온'],
            '혼란': []  # 혼란은 다른 감정과 공존 가능
        }
        
        if max_emotion in conflicts:
            for conflicting in conflicts[max_emotion]:
                if conflicting in adjusted:
                    # 충돌하는 감정의 강도를 줄임
                    conflict_ratio = adjusted[conflicting] / max_score if max_score > 0 else 0
                    if conflict_ratio > 0.7:  # 너무 비슷한 강도라면
                        adjusted[conflicting] *= 0.6  # 충돌 감정 감소
        
        return adjusted
    
    def _apply_emotion_transitions(self, sentences: List[str], scores: Dict[str, float]) -> Dict[str, float]:
        """감정 전이 분석 적용"""
        if len(sentences) < 2:
            return scores
        
        adjusted = scores.copy()
        
        # 문장간 감정 변화 패턴 분석
        sentence_emotions = []
        for sentence in sentences:
            sentence_score = self._calculate_base_scores(sentence)
            if sentence_score:
                primary = max(sentence_score, key=sentence_score.get)
                sentence_emotions.append(primary)
        
        # 감정 전이 패턴에 따른 조정
        if len(sentence_emotions) >= 2:
            for i in range(len(sentence_emotions) - 1):
                current_emotion = sentence_emotions[i]
                next_emotion = sentence_emotions[i + 1]
                
                if current_emotion in self.emotion_transitions:
                    if next_emotion in self.emotion_transitions[current_emotion]:
                        transition_prob = self.emotion_transitions[current_emotion][next_emotion]
                        # 자연스러운 전이라면 다음 감정 강화
                        adjusted[next_emotion] = adjusted.get(next_emotion, 0) * (1 + transition_prob * 0.2)
        
        return adjusted
    
    def _calculate_precision_result(self, scores: Dict[str, float], original_text: str, sentences: List[str]) -> Dict[str, any]:
        """정밀 결과 계산"""
        if not scores or sum(scores.values()) == 0:
            return self._default_result()
        
        # 점수 정규화
        total_score = sum(scores.values())
        normalized_scores = {emotion: score/total_score for emotion, score in scores.items()}
        
        # 주요 감정 결정
        primary_emotion = max(normalized_scores, key=normalized_scores.get)
        primary_score = normalized_scores[primary_emotion]
        
        # 감정 강도 계산 (정밀도 향상)
        emotion_intensity = self._calculate_precise_intensity(primary_score, scores, original_text)
        
        # 신뢰도 계산 (향상된 방식)
        confidence = self._calculate_enhanced_confidence(scores, original_text, sentences)
        
        # 복합 감정 감지 (정밀도 향상)
        mixed_emotions = self._detect_precise_mixed_emotions(normalized_scores, original_text)
        
        # 감정 변화 패턴 분석
        emotion_flow = self._analyze_emotion_flow(sentences)
        
        # 메타데이터
        metadata = {
            'text_length': len(original_text),
            'word_count': len(original_text.split()),
            'sentence_count': len(sentences),
            'emotional_complexity': len([s for s in scores.values() if s > 0.1]),
            'emotion_flow': emotion_flow,
            'dominant_emotion_ratio': primary_score,
            'confidence': confidence
        }
        
        return {
            'primary_emotion': primary_emotion,
            'emotion_intensity': emotion_intensity,
            'emotion_scores': dict(normalized_scores),
            'raw_scores': scores,
            'confidence': confidence,
            'mixed_emotions': mixed_emotions,
            'emotion_flow': emotion_flow,
            'metadata': metadata
        }
    
    def _calculate_precise_intensity(self, primary_score: float, raw_scores: Dict[str, float], text: str) -> float:
        """정밀 강도 계산"""
        # 기본 강도 - 점수를 0-1 범위로 정규화
        base_intensity = min(primary_score / 3.0, 1.0)  # 최대 감정 점수가 대략 3.0이라고 가정
        
        # 텍스트 길이 보정 - 짧은 텍스트에 대해 덜 페널티
        text_length = len(text.strip())
        if text_length <= 10:  # 매우 짧은 텍스트
            length_factor = 1.0
        elif text_length <= 50:  # 짧은 텍스트
            length_factor = 0.8 + (text_length - 10) * 0.2 / 40  # 0.8에서 1.0으로 선형 증가
        else:  # 긴 텍스트
            length_factor = min(text_length / 100, 1.2)
        
        # 감정 단어 밀도 보정 - 더 합리적인 계산
        words = text.split()
        if words:
            emotion_density = sum(raw_scores.values()) / len(words)
            # 감정 밀도가 높을수록 강도 증가, 하지만 과도하지 않게
            density_factor = min(1.0 + emotion_density * 0.2, 1.5)
        else:
            density_factor = 1.0
        
        # 최종 강도 계산
        final_intensity = base_intensity * length_factor * density_factor
        return min(final_intensity, 1.0)
    
    def _calculate_enhanced_confidence(self, scores: Dict[str, float], text: str, sentences: List[str]) -> float:
        """향상된 신뢰도 계산"""
        if not scores:
            return 0.0
        
        text_length = len(text.strip())
        words = text.split()
        
        # 다양한 신뢰도 요소
        factors = {
            'score_magnitude': min(sum(scores.values()) / 5, 1.0),  # 점수 크기 (더 관대하게)
            'text_length': min(text_length / 100, 1.0) if text_length > 10 else 0.8,  # 텍스트 길이 (짧은 텍스트에 덜 페널티)
            'sentence_count': min(len(sentences) / 3, 1.0),  # 문장 수 (더 관대하게)
            'emotion_clarity': max(scores.values()) / sum(scores.values()) if sum(scores.values()) > 0 else 0,  # 감정 명확성
            'vocabulary_richness': len(set(words)) / len(words) if words else 0  # 어휘 다양성
        }
        
        # 짧은 텍스트에 대한 특별 처리
        if text_length <= 10 and max(scores.values()) > 1.0:
            # 짧지만 강한 감정어가 있는 경우 신뢰도 보정
            factors['score_magnitude'] = min(factors['score_magnitude'] * 1.5, 1.0)
        
        # 가중 평균
        weights = [0.3, 0.15, 0.1, 0.3, 0.15]  # score_magnitude와 emotion_clarity에 더 많은 가중치
        confidence = sum(factor * weight for factor, weight in zip(factors.values(), weights))
        
        return min(confidence, 1.0)
    
    def _detect_precise_mixed_emotions(self, normalized_scores: Dict[str, float], text: str) -> List[str]:
        """정밀 복합 감정 감지"""
        mixed_emotions = []
        
        # 임계값 이상의 감정들 찾기
        significant_emotions = {emotion: score for emotion, score in normalized_scores.items() if score > 0.15}
        
        if len(significant_emotions) >= 2:
            sorted_emotions = sorted(significant_emotions.items(), key=lambda x: x[1], reverse=True)
            
            # 상위 2개 감정 비교
            if len(sorted_emotions) >= 2:
                first_emotion, first_score = sorted_emotions[0]
                second_emotion, second_score = sorted_emotions[1]
                
                # 점수 차이가 크지 않으면 복합 감정으로 판단
                if first_score / second_score < 2.0:
                    mixed_emotions.append(f"복합감정: {first_emotion}-{second_emotion}")
        
        # 텍스트 내 직접적인 복합 감정 표현 검사
        complex_patterns = [
            (r'기쁘.*?슬프', '기쁨-슬픔'),
            (r'행복.*?불안', '행복-불안'),
            (r'사랑.*?미워', '사랑-미움'),
            (r'웃.*?울', '웃음-눈물')
        ]
        
        for pattern, emotion_pair in complex_patterns:
            if re.search(pattern, text):
                mixed_emotions.append(f"복합감정: {emotion_pair}")
        
        return list(set(mixed_emotions))  # 중복 제거
    
    def _analyze_emotion_flow(self, sentences: List[str]) -> List[str]:
        """감정 흐름 분석"""
        emotion_flow = []
        
        for sentence in sentences:
            sentence_score = self._calculate_base_scores(sentence)
            if sentence_score:
                primary_emotion = max(sentence_score, key=sentence_score.get)
                emotion_flow.append(primary_emotion)
            else:
                emotion_flow.append('중성')
        
        return emotion_flow
    
    def _calculate_base_scores(self, text: str) -> Dict[str, float]:
        """기본 감정 점수 계산 (기존 메서드 재사용)"""
        scores = defaultdict(float)
        
        for emotion, lexicon in self.emotion_lexicon.items():
            for word, weight in lexicon.items():
                if word in text:
                    count = text.count(word)
                    scores[emotion] += count * weight
                
                # 부분 매칭
                word_root = word.replace('하다', '').replace('되다', '')
                if len(word_root) > 2 and word_root in text:
                    count = text.count(word_root)
                    scores[emotion] += count * weight * 0.7
        
        return dict(scores)
    
    def _apply_context_adjustments(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """문맥 조정 (기존 메서드 재사용)"""
        adjusted_scores = scores.copy()
        
        for pattern_type, patterns in self.context_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    if pattern_type == '긍정_강화':
                        adjusted_scores['행복'] = adjusted_scores.get('행복', 0) * 1.4
                        adjusted_scores['평온'] = adjusted_scores.get('평온', 0) * 1.3
                    elif pattern_type == '부정_강화':
                        for neg_emotion in ['불안', '슬픔', '분노']:
                            adjusted_scores[neg_emotion] = adjusted_scores.get(neg_emotion, 0) * 1.4
                    elif pattern_type == '부정_약화':
                        for emotion in adjusted_scores:
                            adjusted_scores[emotion] *= 0.7
                    elif pattern_type == '복합_감정':
                        adjusted_scores['혼란'] = adjusted_scores.get('혼란', 0) + 1.2
                    elif pattern_type == '감정_전환':
                        # 감정 전환 패턴이 있으면 혼란 증가
                        adjusted_scores['혼란'] = adjusted_scores.get('혼란', 0) + 0.8
        
        return adjusted_scores
    
    def _handle_negation(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """부정어 처리 (향상된 버전)"""
        words = text.split()
        adjusted_scores = scores.copy()
        
        for i, word in enumerate(words):
            if word in self.negation_words:
                # 부정어 영향 범위 확장 (3-5단어)
                for j in range(i+1, min(i+6, len(words))):
                    next_word = words[j]
                    for emotion, lexicon in self.emotion_lexicon.items():
                        if any(next_word in emotion_word for emotion_word in lexicon.keys()):
                            if emotion in ['행복', '평온']:
                                adjusted_scores[emotion] = adjusted_scores.get(emotion, 0) * 0.3
                                # 부정된 긍정 감정은 부정 감정으로 전환
                                adjusted_scores['슬픔'] = adjusted_scores.get('슬픔', 0) + 1.0
                            else:
                                adjusted_scores[emotion] = adjusted_scores.get(emotion, 0) * 1.3
        
        return adjusted_scores
    
    def _apply_intensifiers(self, text: str, scores: Dict[str, float]) -> Dict[str, float]:
        """강조어 처리 (향상된 버전)"""
        adjusted_scores = scores.copy()
        
        for intensifier, multiplier in self.intensifiers.items():
            if intensifier in text:
                # 인근 감정어에만 영향 (전체가 아닌)
                words = text.split()
                for i, word in enumerate(words):
                    if word == intensifier:
                        # 앞뒤 3단어 범위에서 감정어 찾기
                        for j in range(max(0, i-3), min(len(words), i+4)):
                            target_word = words[j]
                            for emotion, lexicon in self.emotion_lexicon.items():
                                if any(target_word in emotion_word for emotion_word in lexicon.keys()):
                                    adjusted_scores[emotion] = adjusted_scores.get(emotion, 0) * multiplier
        
        return adjusted_scores
    
    def _default_result(self) -> Dict[str, any]:
        """기본 결과 - 감정을 감지할 수 없는 경우"""
        return {
            'primary_emotion': '알 수 없음',
            'emotion_intensity': 0.0,
            'emotion_scores': {'알 수 없음': 1.0},
            'raw_scores': {},
            'confidence': 0.0,
            'mixed_emotions': [],
            'emotion_flow': ['알 수 없음'],
            'metadata': {
                'text_length': 0,
                'word_count': 0,
                'sentence_count': 0,
                'emotional_complexity': 0,
                'emotion_flow': ['알 수 없음'],
                'dominant_emotion_ratio': 0.0,
                'confidence': 0.0
            }
        }
    
    def get_precision_insights(self, analysis_result: Dict[str, any]) -> List[str]:
        """정밀 인사이트 제공"""
        insights = []
        
        emotion = analysis_result['primary_emotion']
        intensity = analysis_result['emotion_intensity']
        confidence = analysis_result['confidence']
        mixed = analysis_result['mixed_emotions']
        emotion_flow = analysis_result.get('emotion_flow', [])
        
        # 특수 감정 타입 처리
        if emotion == '무의미한 입력':
            insights.append("🔍 입력된 텍스트가 분석하기 어려운 형태입니다.")
            insights.append("💡 더 구체적이고 의미 있는 내용을 입력해 주세요.")
            insights.append("📝 예: '오늘 꿈에서 바다를 보았다' 또는 '무서운 꿈을 꾸었다'")
            return insights
        elif emotion == '알 수 없음':
            insights.append("❓ 감정을 분석할 수 있는 내용이 부족합니다.")
            insights.append("📖 더 자세한 내용을 추가해 주시면 정확한 분석이 가능합니다.")
            return insights
        
        # 감정 강도 분석
        if intensity > 0.9:
            insights.append(f"🔥 극도로 강한 {emotion} 감정이 감지되었습니다.")
        elif intensity > 0.8:
            insights.append(f"🌟 매우 강한 {emotion} 감정이 감지되었습니다.")
        elif intensity > 0.6:
            insights.append(f"✨ 뚜렷한 {emotion} 감정이 나타납니다.")
        elif intensity > 0.4:
            insights.append(f"📍 중간 정도의 {emotion} 감정이 있습니다.")
        else:
            insights.append(f"🔹 약한 {emotion} 감정이 감지됩니다.")
        
        # 정밀 신뢰도 분석
        if confidence > 0.9:
            insights.append("🎯 분석 결과가 매우 정확하고 신뢰할 만합니다.")
        elif confidence > 0.8:
            insights.append("✅ 분석 결과가 높은 신뢰도를 가집니다.")
        elif confidence > 0.6:
            insights.append("👍 분석 결과가 신뢰할 만합니다.")
        elif confidence > 0.4:
            insights.append("📊 분석 결과에 어느 정도 신뢰도가 있습니다.")
        else:
            insights.append("📝 더 자세한 내용이 있으면 더 정확한 분석이 가능합니다.")
        
        # 감정 흐름 분석
        if len(emotion_flow) > 1:
            if len(set(emotion_flow)) > len(emotion_flow) * 0.7:
                insights.append("🌊 감정의 변화가 많고 복잡한 내용입니다.")
            elif emotion_flow[0] != emotion_flow[-1]:
                insights.append(f"📈 감정이 {emotion_flow[0]}에서 {emotion_flow[-1]}로 변화했습니다.")
            else:
                insights.append("📏 일관된 감정 상태가 유지되고 있습니다.")
        
        # 복합 감정 분석
        if mixed:
            insights.append(f"🔄 복잡한 감정 상태: {', '.join(mixed)}")
        
        # 감정별 맞춤 조언
        if emotion == '불안' and intensity > 0.7:
            insights.append("💙 깊은 호흡이나 명상이 도움이 될 수 있습니다.")
        elif emotion == '행복' and intensity > 0.7:
            insights.append("🌈 이 긍정적인 감정을 기억하고 소중히 간직하세요.")
        elif emotion == '슬픔' and intensity > 0.7:
            insights.append("🤗 자신의 감정을 인정하고 필요시 주변에 도움을 요청하세요.")
        elif emotion == '분노' and intensity > 0.7:
            insights.append("🕊️ 잠시 휴식을 취하고 감정을 진정시키는 것이 좋겠습니다.")
        elif emotion == '혼란' and intensity > 0.6:
            insights.append("🧩 복잡한 상황이지만 시간을 두고 차근차근 정리해보세요.")
        
        return insights
    
    def _is_nonsensical_input(self, text: str) -> bool:
        """무의미한 입력인지 판단"""
        cleaned = text.strip()
        
        # 빈 문자열이나 공백만 있는 경우
        if not cleaned:
            return True
        
        # 너무 짧으면서 의미 있는 한글이 없는 경우
        if len(cleaned) <= 3 and not any(ord(char) >= 0xAC00 and ord(char) <= 0xD7A3 for char in cleaned):
            return True
        
        # 반복되는 같은 문자나 패턴 (예: "aaaaaaa", "1234567")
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
            # 영문자로만 구성되고, 자음/모음 패턴이 무작위적인 경우
            vowels = set('aeiouAEIOU')
            consonants = set('bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ')
            
            if all(char in vowels or char in consonants for char in cleaned if char.isalpha()):
                # 무작위 문자열 판단: 3글자 이상 반복되는 패턴이 있는지 확인
                for i in range(len(cleaned) - 2):
                    pattern = cleaned[i:i+3]
                    if cleaned.count(pattern) >= 2:
                        return True
        
        return False
    
    def _nonsensical_result(self, text: str) -> Dict[str, any]:
        """무의미한 입력에 대한 결과"""
        return {
            'primary_emotion': '무의미한 입력',
            'emotion_intensity': 0.0,
            'emotion_scores': {'무의미한 입력': 1.0},
            'raw_scores': {},
            'confidence': 0.0,
            'mixed_emotions': [],
            'emotion_flow': ['무의미한 입력'],
            'metadata': {
                'text_length': len(text),
                'word_count': len(text.split()),
                'sentence_count': 1,
                'emotional_complexity': 0,
                'emotion_flow': ['무의미한 입력'],
                'dominant_emotion_ratio': 0.0,
                'confidence': 0.0
            }
        }
