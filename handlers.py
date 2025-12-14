# handlers.py
import logging
from telegram import Update
from telegram.ext import ContextTypes
from utils import (
    get_user_info, get_main_keyboard, get_location_keyboard,
    get_weather, get_weather_recommendations, format_weather_message,
    get_cat_url, get_news
)

logger = logging.getLogger(__name__)

async def handle_weather_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик запроса погоды"""
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="🌤️ Для получения погоды мне нужна ваша геолокация.",
        reply_markup=get_location_keyboard()
    )

async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик получения геолокации"""
    chat = update.effective_chat
    location = update.message.location
    
    if location is None:
        lat, lon = 55.7558, 37.6173  # Москва
        await context.bot.send_message(
            chat_id=chat.id,
            text="📍 Геолокация не получена, использую координаты Москвы. Запрашиваю погоду...",
            reply_markup=get_main_keyboard()
        )
    else:
        lat, lon = location.latitude, location.longitude
        await context.bot.send_message(
            chat_id=chat.id,
            text="📍 Получил ваше местоположение. Запрашиваю погоду...",
            reply_markup=get_main_keyboard()
        )
    
    try:
        weather_data = await get_weather(lat, lon)
        
        if weather_data:
            recommendations = get_weather_recommendations(weather_data)
            message = format_weather_message(weather_data, recommendations)
            await context.bot.send_message(
                chat_id=chat.id,
                text=message,
                parse_mode='Markdown',
                reply_markup=get_main_keyboard()
            )
        else:
            await context.bot.send_message(
                chat_id=chat.id,
                text="❌ Не удалось получить данные о погоде. Попробуйте позже.",
                reply_markup=get_main_keyboard()
            )
    except Exception as e:
        logger.error(f"Ошибка в handle_location: {e}")
        await context.bot.send_message(
            chat_id=chat.id,
            text="❌ Произошла ошибка при обработке локации. Попробуйте снова.",
            reply_markup=get_main_keyboard()
        )

async def say_hi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    text = update.message.text
    
    try:
        if text == '🐱 Фото котика':
            cat_url = await get_cat_url()
            if cat_url:
                await context.bot.send_photo(
                    chat_id=user_info[0],
                    photo=cat_url,
                    caption="Случайный котик породы абиссинская! 🐱 (Источник: TheCatAPI)"
                )
            else:
                await context.bot.send_message(
                    chat_id=user_info[0],
                    text="❌ Не удалось получить фото котика. Попробуйте позже.",
                    reply_markup=get_main_keyboard()
                )
                
        elif text == '🤖 Мой аватар':
            avatar_url = f'https://robohash.org/{user_info[6]}?set=set1'
            await context.bot.send_photo(
                chat_id=user_info[0],
                photo=avatar_url,
                caption="Ваш робот-аватар! 🤖"
            )
            
        elif text == '📊 Информация':
            await context.bot.send_message(
                chat_id=user_info[0],
                text=f'📋 Ваши данные:\n\n'
                     f'🆔 ID: {user_info[5]}\n'
                     f'👤 Имя: {user_info[1]}\n'
                     f'📛 Фамилия: {user_info[2]}\n'
                     f'🔖 Username: @{user_info[3]}\n'
                     f'🌐 Язык: {user_info[4]}'
            )
            
        elif text == '📰 Новости':
            news_data = await get_news()
            if news_data:
                message = "📰 *Топ новости:* \n\n"
                for article in news_data:
                    title = article.get('title', 'Без заголовка')
                    url = article.get('url', '')
                    message += f"• {title}\n{url}\n\n"
                await context.bot.send_message(
                    chat_id=user_info[0],
                    text=message,
                    parse_mode='Markdown',
                    reply_markup=get_main_keyboard()
                )
            else:
                await context.bot.send_message(
                    chat_id=user_info[0],
                    text="❌ Не удалось получить новости. Попробуйте позже.",
                    reply_markup=get_main_keyboard()
                )
            
        elif text == '🌤️ Погода':
            await handle_weather_request(update, context)
            
        else:
            image_url = "https://i.pinimg.com/1200x/89/1d/ce/891dce71038bcd0195660865ff662fbb.jpg"
            await context.bot.send_photo(
                chat_id=user_info[0],
                photo=image_url,
                caption="Это Олежка! Фото заряжено на успех!"
            )
            
            await context.bot.send_message(
                chat_id=user_info[0],
                text=f"Привет {user_info[1]}! Используй кнопки для взаимодействия!",
                reply_markup=get_main_keyboard()
            )
    except Exception as e:
        logger.error(f"Ошибка в say_hi: {e}")
        await context.bot.send_message(
            chat_id=user_info[0],
            text="❌ Произошла ошибка при обработке команды. Попробуйте снова.",
            reply_markup=get_main_keyboard()
        )

async def wake_up(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = get_user_info(update)
    
    try:
        image_url2 = "https://i.pinimg.com/736x/73/d7/fb/73d7fb7cce9301d95157e719d496c478.jpg"
        await context.bot.send_photo(
            chat_id=user_info[0],
            photo=image_url2,
            caption="еще тут? тогда рвём пределы!"
        )
        
        await context.bot.send_message(
            chat_id=user_info[0],
            text=f'Привет {user_info[1]}, спасибо, что присоединился!',
            reply_markup=get_main_keyboard()
        )
    except Exception as e:
        logger.error(f"Ошибка в wake_up: {e}")
        await context.bot.send_message(
            chat_id=user_info[0],
            text=f'Привет {user_info[1]}, спасибо, что присоединился! (Фото не загрузилось)',
            reply_markup=get_main_keyboard()
        )