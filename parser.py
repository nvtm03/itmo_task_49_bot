import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import re
from typing import Dict, List, Any
from pathlib import Path

class ITMOParser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def parse_local_html_file(self, file_path: str) -> Dict[str, Any]:
        """Парсит локальный HTML файл"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Извлекаем основную информацию
            program_info = self._extract_program_info(soup)
            curriculum = self._extract_curriculum(soup)
            description = self._extract_description(soup)
            career_info = self._extract_career_info(soup)
            partners = self._extract_partners(soup)
            
            return {
                'program_info': program_info,
                'curriculum': curriculum,
                'description': description,
                'career_info': career_info,
                'partners': partners
            }
        except Exception as e:
            print(f"Ошибка при парсинге файла {file_path}: {e}")
            return {}

    def _extract_program_info(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Извлекает основную информацию о программе"""
        info = {}
        
        # Название программы
        title_elem = soup.find('h1', class_='Information_information__header__fab3I')
        if title_elem:
            info['title'] = title_elem.get_text(strip=True)
        
        # Институт
        institute_elem = soup.find('a', href=re.compile(r'viewfaculty'))
        if institute_elem:
            info['institute'] = institute_elem.get_text(strip=True)
        
        # Основные характеристики
        info_cards = soup.find_all('div', class_='Information_card__rshys')
        for card in info_cards:
            header = card.find('div', class_='Information_card__header__6PpVf')
            text = card.find('div', class_='Information_card__text__txwcx')
            if header and text:
                header_text = header.get_text(strip=True).lower()
                text_value = text.get_text(strip=True)
                
                if 'форма обучения' in header_text:
                    info['study_form'] = text_value
                elif 'длительность' in header_text:
                    info['duration'] = text_value
                elif 'язык обучения' in header_text:
                    info['language'] = text_value
                elif 'стоимость' in header_text:
                    info['cost'] = text_value
                elif 'общежитие' in header_text:
                    info['dormitory'] = text_value
                elif 'военный учебный центр' in header_text:
                    info['military_center'] = text_value
                elif 'гос. аккредитация' in header_text:
                    info['accreditation'] = text_value
                elif 'дополнительные возможности' in header_text:
                    info['additional_features'] = text_value
        
        # Направления подготовки
        directions = []
        directions_table = soup.find('div', class_='Directions_table__o3YjN')
        if directions_table:
            direction_items = directions_table.find_all('div', class_='Directions_table__item__206L0')
            for item in direction_items:
                code_elem = item.find('p')
                name_elem = item.find('h5', class_='Directions_table__name__CklG5')
                if code_elem and name_elem:
                    directions.append({
                        'code': code_elem.get_text(strip=True),
                        'name': name_elem.get_text(strip=True)
                    })
        
        info['directions'] = directions
        
        return info

    def _extract_curriculum(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Извлекает информацию об учебном плане"""
        curriculum = []
        
        # Ищем ссылку на учебный план
        plan_button = soup.find('button', string=re.compile(r'Скачать учебный план'))
        if plan_button:
            parent = plan_button.find_parent('div', class_='StudyPlan_plan__button__R_2QR')
            if parent:
                plan_text = parent.find_previous_sibling('p', class_='StudyPlan_plan__text__vCQyH')
                if plan_text:
                    curriculum.append({
                        'type': 'study_plan',
                        'description': plan_text.get_text(strip=True),
                        'action': 'download'
                    })
        
        # Ищем информацию о дисциплинах в тексте
        about_section = soup.find('div', class_='AboutProgram_aboutProgram__description__Bf9LA')
        if about_section:
            text = about_section.get_text()
            # Извлекаем упоминания о дисциплинах
            if 'машинное обучение' in text.lower():
                curriculum.append({
                    'type': 'discipline',
                    'name': 'Машинное обучение',
                    'description': 'Основы ML и алгоритмов'
                })
            if 'искусственный интеллект' in text.lower():
                curriculum.append({
                    'type': 'discipline',
                    'name': 'Искусственный интеллект',
                    'description': 'Технологии ИИ'
                })
            if 'продуктовый менеджмент' in text.lower():
                curriculum.append({
                    'type': 'discipline',
                    'name': 'Продуктовый менеджмент',
                    'description': 'Управление продуктами'
                })
        
        return curriculum

    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Извлекает описание программы"""
        description = ""
        
        # Ищем описание в секции "о программе"
        about_section = soup.find('div', class_='AboutProgram_aboutProgram__description__Bf9LA')
        if about_section:
            description = about_section.get_text(strip=True)
        
        # Если не нашли, ищем в других местах
        if not description:
            lead_elem = soup.find('span', class_='AboutProgram_aboutProgram__lead__SBgI1')
            if lead_elem:
                description = lead_elem.get_text(strip=True)
        
        return description

    def _extract_career_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Извлекает информацию о карьере"""
        career = {}
        
        # Ищем секцию карьеры
        career_section = soup.find('div', class_='Career_career__Fc883')
        if career_section:
            # Извлекаем заголовок
            title = career_section.find('h2')
            if title:
                career['title'] = title.get_text(strip=True)
            
            # Извлекаем описание карьеры
            description = career_section.find('h5')
            if description:
                career['description'] = description.get_text(strip=True)
            
            # Извлекаем позиции
            positions = []
            if 'ML Engineer' in str(career_section):
                positions.append('ML Engineer')
            if 'Data Engineer' in str(career_section):
                positions.append('Data Engineer')
            if 'AI Product Developer' in str(career_section):
                positions.append('AI Product Developer')
            if 'Data Analyst' in str(career_section):
                positions.append('Data Analyst')
            if 'AI Product Manager' in str(career_section):
                positions.append('AI Product Manager')
            if 'AI Project Manager' in str(career_section):
                positions.append('AI Project Manager')
            
            career['positions'] = positions
        
        return career

    def _extract_partners(self, soup: BeautifulSoup) -> List[str]:
        """Извлекает информацию о партнерах"""
        partners = []
        
        # Ищем секцию партнеров
        partners_section = soup.find('div', class_='Partners_partners__ONVzd')
        if partners_section:
            partner_cards = partners_section.find_all('div', class_='Partners_partners__card__STOzK')
            for card in partner_cards:
                img = card.find('img')
                if img and img.get('alt'):
                    partners.append(img['alt'])
        
        return partners

    def parse_all_local_programs(self) -> Dict[str, Any]:
        """Парсит все локальные HTML файлы программ"""
        programs_data = {}
        
        # Пути к HTML файлам
        html_files = {
            'ai': 'ai_program.html',
            'ai_product': 'ai_product_program.html'
        }
        
        for program_key, filename in html_files.items():
            file_path = Path(filename)
            if file_path.exists():
                print(f"Парсинг файла: {filename}")
                program_data = self.parse_local_html_file(str(file_path))
                if program_data:
                    programs_data[program_key] = program_data
                    print(f"✅ Успешно обработан {program_key}")
                else:
                    print(f"❌ Ошибка при обработке {program_key}")
            else:
                print(f"⚠️ Файл не найден: {filename}")
        
        return programs_data

    def save_data(self, data: Dict[str, Any], filename: str = 'itmo_programs.json'):
        """Сохраняет данные в JSON файл"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"✅ Данные сохранены в {filename}")
        except Exception as e:
            print(f"❌ Ошибка при сохранении: {e}")

    def get_program_summary(self, program_data: Dict[str, Any]) -> str:
        """Создает краткое описание программы"""
        if not program_data:
            return "Данные о программе не найдены"
        
        info = program_data.get('program_info', {})
        description = program_data.get('description', '')
        career = program_data.get('career_info', {})
        
        summary = f"🎓 {info.get('title', 'Программа')}\n\n"
        
        if info.get('institute'):
            summary += f"🏛️ {info['institute']}\n"
        if info.get('duration'):
            summary += f"⏱️ Длительность: {info['duration']}\n"
        if info.get('study_form'):
            summary += f"📚 Форма обучения: {info['study_form']}\n"
        if info.get('cost'):
            summary += f"💰 Стоимость: {info['cost']}\n"
        
        if description:
            # Обрезаем описание до разумной длины
            short_desc = description[:200] + "..." if len(description) > 200 else description
            summary += f"\n📝 {short_desc}\n"
        
        if career.get('positions'):
            summary += f"\n💼 Карьерные возможности:\n"
            for pos in career['positions'][:3]:  # Показываем первые 3 позиции
                summary += f"• {pos}\n"
        
        return summary

def main():
    """Основная функция для тестирования парсера"""
    parser = ITMOParser()
    
    print("🚀 Запуск парсера ИТМО...")
    
    # Парсим все программы
    programs_data = parser.parse_all_local_programs()
    
    if programs_data:
        print(f"\n✅ Обработано программ: {len(programs_data)}")
        
        # Показываем краткую информацию о каждой программе
        for program_key, program_data in programs_data.items():
            print(f"\n{'='*50}")
            print(f"📋 Программа: {program_key.upper()}")
            print('='*50)
            
            summary = parser.get_program_summary(program_data)
            print(summary)
        
        # Сохраняем данные
        parser.save_data(programs_data)
        
        print(f"\n🎉 Парсинг завершен! Данные сохранены в itmo_programs.json")
    else:
        print("❌ Не удалось обработать ни одной программы")

if __name__ == "__main__":
    main() 