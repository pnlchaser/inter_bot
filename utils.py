# utils.py
import os
import random
import logging
import aiohttp
import requests
from datetime import datetime
from typing import Optional, Dict, Any, List

TOKEN_WEATHER = os.getenv('WEATHER_API_KEY')

logger = logging.getLogger(__name__)

def get_main_keyboard():
    from telegram import ReplyKeyboardMarkup, KeyboardButton
    return ReplyKeyboardMarkup([
        ['🐱 Фото котика', '🤖 Мой аватар'],
        ['📊 Информация', '📰 Новости'],
        ['🌤️ Погода']
    ], resize_keyboard=True)

def get_location_keyboard():
    from telegram import ReplyKeyboardMarkup, KeyboardButton
    keyboard = [[KeyboardButton('📍 Отправить местоположение', request_location=True)]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

async def get_weather(lat: float, lon: float) -> Optional[Dict[str, Any]]:
    """Получает данные о погоде через OpenWeatherMap API"""
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={TOKEN_WEATHER}&units=metric&lang=ru"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    required_keys = ['main', 'weather', 'wind', 'name']
                    if all(key in data for key in required_keys):
                        return data
    except Exception as e:
        logger.error(f"Ошибка в get_weather: {e}")
    return None

def get_weather_recommendations(weather_data: Dict[str, Any]) -> list:
    """Генерирует рекомендации на основе погодных условий"""
    try:
        temp = weather_data['main']['temp']
        description = weather_data['weather'][0]['description']
        humidity = weather_data['main']['humidity']
        wind_speed = weather_data['wind']['speed']
        weather_main = weather_data['weather'][0]['main']
    except (KeyError, IndexError) as e:
        logger.warning(f"Ошибка доступа к ключам в данных погоды: {e}")
        return ["Данные о погоде неполные."]
    
    recommendations = []
    
    if temp < -15:
        recommendations.append("🧊 Экстремальный холод! Оставайтесь в тепле")
    elif temp < -5:
        recommendations.append("❄️ Сильный мороз! Термобелье обязательно")
    elif temp < 0:
        recommendations.append("🥶 Морозно! Пуховик и шапка")
    elif temp < 5:
        recommendations.append("🌨️ Холодно! Теплая куртка и шарф")
    elif temp < 10:
        recommendations.append("🍂 Прохладно! Демисезонная куртка")
    elif temp < 15:
        recommendations.append("🌤️ Свежо! Легкая куртка или кофта")
    elif temp < 20:
        recommendations.append("😊 Комфортно! Можно в футболке")
    elif temp < 25:
        recommendations.append("☀️ Тепло! Легкая одежда")
    elif temp < 30:
        recommendations.append("🔥 Жарко! Шорты и майка")
    else:
        recommendations.append("🥵 Знойно! Пейте больше воды")
    
    weather_emojis = {
        'Thunderstorm': '⛈️', 'Drizzle': '🌦️', 'Rain': '🌧️', 'Snow': '❄️',
        'Mist': '🌫️', 'Smoke': '💨', 'Haze': '😶‍🌫️', 'Dust': '🏜️', 'Fog': '🌁',
        'Sand': '🐫', 'Ash': '🌋', 'Squall': '💨', 'Tornado': '🌪️', 'Clear': '☀️', 'Clouds': '☁️'
    }
    
    emoji = weather_emojis.get(weather_main, '🌤️')
    
    if weather_main == 'Thunderstorm':
        recommendations.append(f"{emoji} Гроза! Оставайтесь в помещении")
    elif weather_main == 'Rain':
        if 'ливень' in description.lower() or 'сильный' in description.lower():
            recommendations.append(f"{emoji} Сильный дождь! Не забудьте зонт и дождевик")
        else:
            recommendations.append(f"{emoji} Дождь! Зонт будет кстати")
    elif weather_main == 'Snow':
        recommendations.append(f"{emoji} Снег! Непромокаемая обувь и перчатки")
    elif weather_main == 'Clear':
        recommendations.append(f"{emoji} Ясно! Идеально для прогулок")
    elif weather_main == 'Clouds':
        if 'пасмурно' in description.lower():
            recommendations.append(f"{emoji} Пасмурно, но уютно")
        else:
            recommendations.append(f"{emoji} Облачно, комфортно для прогулок")
    
    if humidity > 90:
        recommendations.append("💧 Очень высокая влажность! Ощущается душно")
    elif humidity > 75:
        recommendations.append("💦 Повышенная влажность")
    elif humidity < 20:
        recommendations.append("🏜️ Сухой воздух! Увлажняйте кожу")
    
    if wind_speed > 15:
        recommendations.append("💨 Ураганный ветер! Будьте осторожны")
    elif wind_speed > 10:
        recommendations.append("🌬️ Очень ветрено! Куртка с капюшоном")
    elif wind_speed > 5:
        recommendations.append("🍃 Ветрено! Прическа может пострадать")
    
    return recommendations

def get_weather_emoji(weather_main: str, temp: float) -> str:
    """Возвращает уникальный эмодзи для погоды"""
    emoji_map = {
        'Thunderstorm': '⛈️', 'Drizzle': '🌦️', 'Rain': '🌧️', 'Snow': '❄️',
        'Mist': '🌫️', 'Smoke': '💨', 'Haze': '😶‍🌫️', 'Dust': '🏜️', 'Fog': '🌁',
        'Sand': '🐫', 'Ash': '🌋', 'Squall': '💨', 'Tornado': '🌪️',
        'Clear': '☀️' if temp > 15 else '🌞', 'Clouds': '☁️'
    }
    return emoji_map.get(weather_main, '🌤️')

def format_weather_message(weather_data: Dict[str, Any], recommendations: list) -> str:
    """Форматирует сообщение с погодой и рекомендациями"""
    try:
        city = weather_data['name']
        temp = round(weather_data['main']['temp'])
        feels_like = round(weather_data['main']['feels_like'])
        description = weather_data['weather'][0]['description'].capitalize()
        humidity = weather_data['main']['humidity']
        wind_speed = weather_data['wind']['speed']
        pressure = weather_data['main']['pressure']
        weather_main = weather_data['weather'][0]['main']
    except (KeyError, IndexError) as e:
        logger.warning(f"Ошибка форматирования сообщения о погоде: {e}")
        return "Ошибка в данных погоды."
    
    weather_emoji = get_weather_emoji(weather_main, temp)
    
    now = datetime.now()
    if 5 <= now.hour < 12:
        greeting = "🌅 Доброе утро!"
    elif 12 <= now.hour < 18:
        greeting = "☀️ Добрый день!"
    elif 18 <= now.hour < 23:
        greeting = "🌇 Добрый вечер!"
    else:
        greeting = "🌙 Доброй ночи!"
    
    message = f"""{greeting}

{weather_emoji} *ПОГОДНЫЙ ОТЧЕТ ДЛЯ ВАС* {weather_emoji}

🏙️ *Местоположение:* {city}
📊 *Температура:* {temp}°C
💭 *Ощущается как:* {feels_like}°C
🌬️ *Ветер:* {wind_speed} м/с
💧 *Влажность:* {humidity}%
📡 *Давление:* {pressure} гПа
🌈 *Состояние:* {description}

🎯 *ВАШИ ПЕРСОНАЛЬНЫЕ РЕКОМЕНДАЦИИ:*
"""
    
    for rec in recommendations:
        message += f"• {rec}\n"
    
    if temp > 25:
        message += f"\n💫 *Итог:* Идеально для летних активностей!"
    elif temp > 15:
        message += f"\n💫 *Итог:* Отличная погода для прогулок!"
    elif temp > 5:
        message += f"\n💫 *Итог:* Комфортно с правильной одеждой!"
    else:
        message += f"\n💫 *Итог:* Тепло одевайтесь и берегите себя!"
    
    message += f"\n⏰ *Обновлено:* {datetime.now().strftime('%H:%M:%S')}"
    
    return message

def get_user_info(update) -> tuple:
    """Получает информацию о пользователе"""
    chat_id = update.effective_chat.id
    user = update.effective_user
    message = update.effective_message
    timestamp = int(message.date.timestamp())
    first_name = user.first_name or "Не указано"
    last_name = user.last_name or "Не указано"
    username = user.username or "Не указано"
    language_code = user.language_code or "Не указано"
    user_id = user.id
    avatar_str = f"{first_name.lower()}{user_id}"
    return chat_id, first_name, last_name, username, language_code, user_id, avatar_str

async def get_news() -> Optional[List[Dict[str, Any]]]:
    """Получает топ новости из открытого API без ключа"""
    url = "https://saurav.tech/NewsAPI/top-headlines/category/general/ru.json"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if 'articles' in data:
                        return data['articles'][:5]  # Топ 5 новостей
    except Exception as e:
        logger.error(f"Ошибка в get_news: {e}")
    return None

async def get_cat_url() -> Optional[str]:
    """Получает URL случайного фото котика из TheCatAPI"""
    url = "https://api.thecatapi.com/v1/images/search?breed_ids=abys&limit=1"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and 'url' in data[0]:
                        return data[0]['url']
    except Exception as e:
        logger.error(f"Ошибка в get_cat_url: {e}")
    return None