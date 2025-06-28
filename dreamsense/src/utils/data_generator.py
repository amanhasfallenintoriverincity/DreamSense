"""
가상 데이터 생성기

꿈 일기 분석을 위한 시뮬레이션 데이터를 생성합니다.
다양한 감정 상태, 시나리오, 개인별 특성을 반영한 가상 꿈 데이터를 만듭니다.
"""

import random
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import uuid


class DreamDataGenerator:
    """꿈 일기 데이터 생성기"""
    
    def __init__(self):
        """생성기 초기화"""
        self.emotions = {
            '행복': ['기쁘다', '즐겁다', '웃다', '밝다', '따뜻하다', '사랑하다'],
            '불안': ['걱정되다', '두렵다', '떨리다', '긴장하다', '초조하다', '불안하다'],
            '슬픔': ['슬프다', '우울하다', '눈물나다', '외롭다', '쓸쓸하다', '비참하다'],
            '분노': ['화나다', '짜증나다', '분하다', '억울하다', '속상하다', '열받다'],
            '평온': ['편안하다', '고요하다', '차분하다', '평화롭다', '안정되다', '여유롭다'],
            '혼란': ['헷갈리다', '복잡하다', '어지럽다', '당황하다', '혼란스럽다', '어리둥절하다']
        }
        
        self.characters = [
            '가족', '친구', '동료', '선생님', '연인', '낯선 사람', '유명인', 
            '어린이', '노인', '의사', '경찰', '동물', '몬스터'
        ]
        
        self.locations = [
            '집', '학교', '회사', '공원', '바다', '산', '도시', '마을', 
            '지하철', '비행기', '병원', '상점', '카페', '도서관', '숲'
        ]
        
        self.activities = [
            '걷다', '뛰다', '날다', '떨어지다', '쫓기다', '대화하다', '먹다',
            '공부하다', '일하다', '놀다', '여행하다', '운전하다', '수영하다', '싸우다'
        ]
        
        self.objects = [
            '물', '불', '자동차', '책', '음식', '돈', '선물', '편지',
            '휴대폰', '거울', '열쇠', '문', '계단', '꽃', '새'
        ]
        
        # 심리 상태 정의
        self.psychological_states = [
            '평온', '스트레스', '불안', '우울', '행복', '혼란'
        ]
    
    def generate_single_dream(self, 
                            user_id: Optional[str] = None, 
                            date: Optional[datetime] = None,
                            emotion_bias: Optional[str] = None) -> Dict[str, Any]:
        """단일 꿈 데이터 생성
        
        Args:
            user_id: 사용자 ID
            date: 꿈을 꾼 날짜
            emotion_bias: 감정 편향 (특정 감정 강화)
            
        Returns:
            꿈 데이터 딕셔너리
        """
        if user_id is None:
            user_id = str(uuid.uuid4())[:8]
            
        if date is None:
            # 최근 30일 내 랜덤 날짜
            date = datetime.now() - timedelta(days=random.randint(0, 30))
        
        # 기본 감정 선택 (편향 고려)
        if emotion_bias and emotion_bias in self.emotions:
            primary_emotion = emotion_bias
        else:
            primary_emotion = random.choice(list(self.emotions.keys()))
        
        # 꿈 구성 요소 선택
        characters = random.sample(self.characters, random.randint(1, 3))
        locations = random.sample(self.locations, random.randint(1, 2))
        activities = random.sample(self.activities, random.randint(2, 4))
        objects = random.sample(self.objects, random.randint(1, 3))
        
        # 꿈 내용 생성
        dream_content = self._generate_dream_content(
            primary_emotion, characters, locations, activities, objects
        )
        
        # 메타데이터 생성
        dream_data = {
            'dream_id': str(uuid.uuid4()),
            'user_id': user_id,
            'date': date.strftime('%Y-%m-%d'),
            'time': date.strftime('%H:%M:%S'),
            'content': dream_content,
            'primary_emotion': primary_emotion,
            'emotion_intensity': random.uniform(0.3, 1.0),
            'clarity': random.uniform(0.4, 1.0),  # 꿈 기억 명료도
            'length': len(dream_content),
            'characters': characters,
            'locations': locations,
            'activities': activities,
            'objects': objects,
            'lucid_dream': random.choice([True, False]) if random.random() < 0.1 else False,
            'nightmare': primary_emotion in ['불안', '분노'] and random.random() < 0.3,
            'recurring': random.choice([True, False]) if random.random() < 0.15 else False
        }
        
        return dream_data
    
    def _generate_dream_content(self, 
                              emotion: str, 
                              characters: List[str], 
                              locations: List[str], 
                              activities: List[str], 
                              objects: List[str]) -> str:
        """꿈 내용 텍스트 생성
        
        Args:
            emotion: 주요 감정
            characters: 등장인물
            locations: 장소
            activities: 활동
            objects: 사물
            
        Returns:
            생성된 꿈 내용 텍스트
        """
        emotion_words = self.emotions[emotion]
        
        # 템플릿 기반 문장 생성
        templates = [
            f"꿈에서 {random.choice(locations)}에 있었다. {random.choice(characters)}와 함께 {random.choice(activities)}를 했다.",
            f"{random.choice(characters)}이 나타나서 {random.choice(activities)}를 했다. 기분이 {random.choice(emotion_words)}었다.",
            f"{random.choice(locations)}에서 {random.choice(objects)}를 발견했다. {random.choice(activities)}하려고 했지만 {random.choice(emotion_words)}었다.",
            f"갑자기 {random.choice(locations)}로 이동했다. {random.choice(characters)}들이 {random.choice(activities)}하고 있었다.",
            f"{random.choice(objects)}가 {random.choice(emotion_words)}게 느껴졌다. {random.choice(activities)}하면서 {random.choice(characters)}와 대화했다."
        ]
        
        # 2-4개 문장으로 꿈 구성
        num_sentences = random.randint(2, 4)
        selected_templates = random.sample(templates, min(num_sentences, len(templates)))
        
        dream_text = " ".join(selected_templates)
        
        # 감정에 따른 추가 문장
        if emotion == '불안':
            dream_text += f" 계속 {random.choice(['쫓기는', '떨어지는', '길을 잃는'])} 느낌이었다."
        elif emotion == '행복':
            dream_text += f" 정말 {random.choice(['즐거운', '행복한', '기쁜'])} 꿈이었다."
        elif emotion == '슬픔':
            dream_text += f" 깨고 나서도 {random.choice(['슬픈', '우울한', '외로운'])} 기분이 남아있었다."
        
        return dream_text
    
    def generate_user_dreams(self, 
                           user_id: str, 
                           num_dreams: int = 30,
                           start_date: Optional[datetime] = None,
                           psychological_pattern: Optional[str] = None) -> List[Dict[str, Any]]:
        """특정 사용자의 꿈 데이터 생성
        
        Args:
            user_id: 사용자 ID
            num_dreams: 생성할 꿈 개수
            start_date: 시작 날짜
            psychological_pattern: 심리적 패턴 ('improving', 'declining', 'stable')
            
        Returns:
            꿈 데이터 리스트
        """
        if start_date is None:
            start_date = datetime.now() - timedelta(days=num_dreams)
        
        dreams = []
        
        for i in range(num_dreams):
            dream_date = start_date + timedelta(days=i)
            
            # 심리적 패턴에 따른 감정 편향
            emotion_bias = None
            if psychological_pattern == 'declining':
                # 시간이 지날수록 부정적 감정 증가
                negative_prob = 0.3 + (i / num_dreams) * 0.4
                if random.random() < negative_prob:
                    emotion_bias = random.choice(['불안', '슬픔', '분노'])
            elif psychological_pattern == 'improving':
                # 시간이 지날수록 긍정적 감정 증가
                positive_prob = 0.3 + (i / num_dreams) * 0.4
                if random.random() < positive_prob:
                    emotion_bias = random.choice(['행복', '평온'])
            
            dream = self.generate_single_dream(
                user_id=user_id,
                date=dream_date,
                emotion_bias=emotion_bias
            )
            dreams.append(dream)
        
        return dreams
    
    def generate_dataset(self, 
                        num_users: int = 10, 
                        dreams_per_user: int = 30) -> pd.DataFrame:
        """전체 데이터셋 생성
        
        Args:
            num_users: 사용자 수
            dreams_per_user: 사용자당 꿈 개수
            
        Returns:
            꿈 데이터 DataFrame
        """
        all_dreams = []
        
        patterns = ['stable', 'improving', 'declining']
        
        for user_idx in range(num_users):
            user_id = f"user_{user_idx:03d}"
            pattern = random.choice(patterns)
            
            user_dreams = self.generate_user_dreams(
                user_id=user_id,
                num_dreams=dreams_per_user,
                psychological_pattern=pattern
            )
            
            all_dreams.extend(user_dreams)
        
        df = pd.DataFrame(all_dreams)
        
        # 심리 상태 레이블 추가 (감정 기반)
        def assign_psychological_state(row):
            emotion = row['primary_emotion']
            intensity = row['emotion_intensity']
            
            if emotion == '행복' and intensity > 0.7:
                return '행복'
            elif emotion in ['불안', '분노'] and intensity > 0.6:
                return '스트레스'
            elif emotion == '슬픔' and intensity > 0.6:
                return '우울'
            elif emotion in ['불안'] and intensity > 0.7:
                return '불안'
            elif emotion in ['혼란'] and intensity > 0.6:
                return '혼란'
            else:
                return '평온'
        
        df['psychological_state'] = df.apply(assign_psychological_state, axis=1)
        
        return df
    
    def save_dataset(self, 
                    df: pd.DataFrame, 
                    filepath: str = "data/dream_dataset.csv") -> None:
        """데이터셋을 파일로 저장
        
        Args:
            df: 저장할 DataFrame
            filepath: 저장 경로
        """
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"데이터셋이 {filepath}에 저장되었습니다.")
        print(f"총 {len(df)}개의 꿈 데이터, {df['user_id'].nunique()}명의 사용자")


# 사용 예시
if __name__ == "__main__":
    generator = DreamDataGenerator()
    
    # 단일 꿈 생성 테스트
    single_dream = generator.generate_single_dream()
    print("=== 단일 꿈 예시 ===")
    print(f"내용: {single_dream['content']}")
    print(f"감정: {single_dream['primary_emotion']}")
    print(f"강도: {single_dream['emotion_intensity']:.2f}")
    
    # 데이터셋 생성
    print("\n=== 데이터셋 생성 중 ===")
    dataset = generator.generate_dataset(num_users=5, dreams_per_user=20)
    
    # 기본 통계
    print(f"\n=== 데이터셋 통계 ===")
    print(f"총 데이터 수: {len(dataset)}")
    print(f"사용자 수: {dataset['user_id'].nunique()}")
    print(f"감정 분포:\n{dataset['primary_emotion'].value_counts()}")
    print(f"심리 상태 분포:\n{dataset['psychological_state'].value_counts()}")
