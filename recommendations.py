import json
import re
from typing import Dict, List, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class RecommendationEngine:
    def __init__(self, programs_data: Dict[str, Any]):
        self.programs_data = programs_data
        self.vectorizer = TfidfVectorizer(
            stop_words=['и', 'в', 'на', 'с', 'по', 'для', 'от', 'до', 'из', 'за', 'а', 'но', 'или', 'если', 'то', 'когда', 'где', 'как', 'что', 'это', 'также', 'еще', 'уже', 'все', 'всего', 'всех', 'каждый', 'любой', 'другой', 'новый', 'старый', 'большой', 'маленький', 'хороший', 'плохой'],
            max_features=1000,
            ngram_range=(1, 2)
        )
        self._prepare_data()

    def _prepare_data(self):
        """Подготавливает данные для анализа"""
        self.program_texts = {}
        self.program_features = {}
        
        for program_key, program_data in self.programs_data.items():
            # Собираем весь текст программы
            text_parts = []
            
            # Основная информация
            info = program_data.get('program_info', {})
            if info.get('title'):
                text_parts.append(info['title'])
            if info.get('institute'):
                text_parts.append(info['institute'])
            if info.get('additional_features'):
                text_parts.append(info['additional_features'])
            
            # Описание
            if program_data.get('description'):
                text_parts.append(program_data['description'])
            
            # Карьера
            career = program_data.get('career_info', {})
            if career.get('description'):
                text_parts.append(career['description'])
            if career.get('positions'):
                text_parts.append(' '.join(career['positions']))
            
            # Учебный план
            curriculum = program_data.get('curriculum', [])
            for item in curriculum:
                if isinstance(item, dict):
                    if item.get('name'):
                        text_parts.append(item['name'])
                    if item.get('description'):
                        text_parts.append(item['description'])
            
            # Партнеры
            partners = program_data.get('partners', [])
            if partners:
                text_parts.append(' '.join(partners))
            
            # Объединяем весь текст
            full_text = ' '.join(text_parts)
            self.program_texts[program_key] = full_text
            
            # Извлекаем ключевые особенности
            self.program_features[program_key] = {
                'directions_count': len(info.get('directions', [])),
                'has_ml': 'машинное обучение' in full_text.lower() or 'ml' in full_text.lower(),
                'has_ai': 'искусственный интеллект' in full_text.lower() or 'ai' in full_text.lower(),
                'has_product': 'продукт' in full_text.lower() or 'менеджмент' in full_text.lower(),
                'has_data': 'данные' in full_text.lower() or 'data' in full_text.lower(),
                'career_positions': len(career.get('positions', [])),
                'partners_count': len(partners)
            }

    def get_program_comparison(self) -> Dict[str, Any]:
        """Сравнивает программы по различным параметрам"""
        comparison = {}
        
        for program_key, features in self.program_features.items():
            comparison[program_key] = {
                'directions_count': features['directions_count'],
                'has_ml': features['has_ml'],
                'has_ai': features['has_ai'],
                'has_product': features['has_product'],
                'has_data': features['has_data'],
                'career_positions': features['career_positions'],
                'partners_count': features['partners_count']
            }
        
        return comparison

    def recommend_disciplines(self, background: str, interests: List[str], 
                           preferred_program: str = None) -> List[Dict[str, Any]]:
        """Рекомендует дисциплины на основе бэкграунда и интересов"""
        recommendations = []
        
        # Определяем, какую программу анализировать
        target_program = preferred_program or 'ai'
        if target_program not in self.programs_data:
            return recommendations
        
        program_data = self.programs_data[target_program]
        curriculum = program_data.get('curriculum', [])
        
        # Создаем вектор для интересов пользователя
        user_interests_text = ' '.join(interests).lower()
        
        for item in curriculum:
            if isinstance(item, dict) and item.get('name'):
                discipline_name = item['name'].lower()
                discipline_desc = item.get('description', '').lower()
                
                # Вычисляем релевантность
                relevance_score = 0
                
                # Проверяем соответствие интересам
                for interest in interests:
                    interest_lower = interest.lower()
                    if interest_lower in discipline_name or interest_lower in discipline_desc:
                        relevance_score += 2
                
                # Проверяем соответствие бэкграунду
                background_lower = background.lower()
                if background_lower in discipline_name or background_lower in discipline_desc:
                    relevance_score += 1
                
                # Проверяем общие ключевые слова
                if any(word in discipline_name for word in ['машинное обучение', 'ml', 'искусственный интеллект', 'ai', 'данные', 'data']):
                    relevance_score += 1
                
                if relevance_score > 0:
                    recommendations.append({
                        'name': item['name'],
                        'description': item.get('description', ''),
                        'type': item.get('type', 'discipline'),
                        'relevance_score': relevance_score,
                        'reason': self._get_recommendation_reason(item, background, interests)
                    })
        
        # Сортируем по релевантности
        recommendations.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return recommendations[:5]  # Возвращаем топ-5

    def _get_recommendation_reason(self, discipline: Dict[str, Any], 
                                 background: str, interests: List[str]) -> str:
        """Генерирует объяснение рекомендации"""
        reasons = []
        
        discipline_name = discipline.get('name', '').lower()
        discipline_desc = discipline.get('description', '').lower()
        
        # Проверяем соответствие бэкграунду
        if background.lower() in discipline_name or background.lower() in discipline_desc:
            reasons.append(f"соответствует вашему бэкграунду в области {background}")
        
        # Проверяем соответствие интересам
        matching_interests = []
        for interest in interests:
            if interest.lower() in discipline_name or interest.lower() in discipline_desc:
                matching_interests.append(interest)
        
        if matching_interests:
            reasons.append(f"соответствует вашим интересам: {', '.join(matching_interests)}")
        
        # Общие причины
        if 'машинное обучение' in discipline_name or 'ml' in discipline_name:
            reasons.append("ключевая дисциплина для работы с ИИ")
        elif 'искусственный интеллект' in discipline_name or 'ai' in discipline_name:
            reasons.append("основа современной разработки")
        elif 'продукт' in discipline_name or 'менеджмент' in discipline_name:
            reasons.append("важно для управления проектами")
        
        if reasons:
            return '; '.join(reasons)
        else:
            return "рекомендуется для расширения кругозора"

    def get_program_recommendation(self, background: str, interests: List[str], 
                                 goals: List[str]) -> Dict[str, Any]:
        """Рекомендует программу на основе бэкграунда, интересов и целей"""
        scores = {}
        
        for program_key, features in self.program_features.items():
            score = 0
            
            # Оценка по бэкграунду
            background_lower = background.lower()
            if 'инноватика' in background_lower:
                if features['has_product']:
                    score += 3
                if features['has_ai']:
                    score += 2
            elif 'программирование' in background_lower or 'информатика' in background_lower:
                if features['has_ml'] or features['has_ai']:
                    score += 3
                if features['has_data']:
                    score += 2
            elif 'математика' in background_lower:
                if features['has_ml']:
                    score += 3
                if features['has_data']:
                    score += 2
            
            # Оценка по интересам
            for interest in interests:
                interest_lower = interest.lower()
                if 'машинное обучение' in interest_lower or 'ml' in interest_lower:
                    if features['has_ml']:
                        score += 2
                if 'искусственный интеллект' in interest_lower or 'ai' in interest_lower:
                    if features['has_ai']:
                        score += 2
                if 'продукт' in interest_lower or 'менеджмент' in interest_lower:
                    if features['has_product']:
                        score += 2
                if 'данные' in interest_lower or 'аналитика' in interest_lower:
                    if features['has_data']:
                        score += 2
            
            # Оценка по целям
            for goal in goals:
                goal_lower = goal.lower()
                if 'работа' in goal_lower or 'карьера' in goal_lower:
                    score += features['career_positions'] * 0.5
                if 'исследование' in goal_lower or 'наука' in goal_lower:
                    if features['has_ml'] or features['has_ai']:
                        score += 2
                if 'стартап' in goal_lower or 'бизнес' in goal_lower:
                    if features['has_product']:
                        score += 2
            
            # Бонус за количество направлений и партнеров
            score += features['directions_count'] * 0.3
            score += features['partners_count'] * 0.2
            
            scores[program_key] = score
        
        # Находим лучшую программу
        best_program = max(scores.keys(), key=lambda k: scores[k])
        
        return {
            'recommended_program': best_program,
            'scores': scores,
            'explanation': self._get_program_explanation(best_program, background, interests, goals)
        }

    def _get_program_explanation(self, program_key: str, background: str, 
                                interests: List[str], goals: List[str]) -> str:
        """Генерирует объяснение рекомендации программы"""
        program_name = self.programs_data[program_key]['program_info'].get('title', program_key.upper())
        
        explanation_parts = [f"Программа '{program_name}' подходит для:"]
        
        # Анализируем соответствие бэкграунду
        if 'инноватика' in background.lower():
            explanation_parts.append("• Вашего инновационного бэкграунда")
        elif 'программирование' in background.lower() or 'информатика' in background.lower():
            explanation_parts.append("• Вашего технического образования")
        elif 'математика' in background.lower():
            explanation_parts.append("• Вашей математической подготовки")
        
        # Анализируем соответствие интересам
        matching_interests = []
        for interest in interests:
            if any(word in interest.lower() for word in ['машинное обучение', 'ml', 'искусственный интеллект', 'ai', 'продукт', 'менеджмент', 'данные']):
                matching_interests.append(interest)
        
        if matching_interests:
            explanation_parts.append(f"• Ваших интересов: {', '.join(matching_interests)}")
        
        # Анализируем соответствие целям
        if any('работа' in goal.lower() or 'карьера' in goal.lower() for goal in goals):
            explanation_parts.append("• Построения карьеры в IT-сфере")
        if any('исследование' in goal.lower() or 'наука' in goal.lower() for goal in goals):
            explanation_parts.append("• Научно-исследовательской деятельности")
        if any('стартап' in goal.lower() or 'бизнес' in goal.lower() for goal in goals):
            explanation_parts.append("• Создания собственного бизнеса")
        
        return '\n'.join(explanation_parts)

    def get_program_details(self, program_key: str) -> Dict[str, Any]:
        """Получает детальную информацию о программе"""
        if program_key not in self.programs_data:
            return {}
        
        program_data = self.programs_data[program_key]
        
        return {
            'basic_info': program_data.get('program_info', {}),
            'description': program_data.get('description', ''),
            'curriculum': program_data.get('curriculum', []),
            'career': program_data.get('career_info', {}),
            'partners': program_data.get('partners', []),
            'features': self.program_features.get(program_key, {})
        }

    def search_programs(self, query: str) -> List[Dict[str, Any]]:
        """Поиск программ по запросу"""
        if not hasattr(self, 'tfidf_matrix'):
            # Создаем TF-IDF матрицу при первом поиске
            texts = list(self.program_texts.values())
            self.tfidf_matrix = self.vectorizer.fit_transform(texts)
            self.feature_names = self.vectorizer.get_feature_names_out()
        
        # Векторизуем запрос
        query_vector = self.vectorizer.transform([query])
        
        # Вычисляем косинусное сходство
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Сортируем результаты
        program_keys = list(self.program_texts.keys())
        results = []
        
        for i, similarity in enumerate(similarities):
            if similarity > 0.1:  # Минимальный порог релевантности
                results.append({
                    'program_key': program_keys[i],
                    'similarity': similarity,
                    'title': self.programs_data[program_keys[i]]['program_info'].get('title', ''),
                    'description': self.programs_data[program_keys[i]].get('description', '')[:200] + '...'
                })
        
        # Сортируем по релевантности
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results 