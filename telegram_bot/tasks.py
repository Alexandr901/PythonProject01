import asyncio
from datetime import datetime, timedelta

import requests
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from habits.models import Habit


@shared_task
def send_telegram_notification(chat_id, message):
    """Отправка уведомления в Telegram"""
    bot_token = settings.TELEGRAM_BOT_TOKEN
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return {"status": "success", "chat_id": chat_id}
    except Exception as e:
        return {"status": "error", "chat_id": chat_id, "error": str(e)}


@shared_task
def send_habit_reminders():
    """Отправка напоминаний о привычках"""
    now = timezone.localtime()
    current_time = now.time()

    # Получаем привычки, которые нужно выполнить в это время
    habits = Habit.objects.filter(
        time__hour=current_time.hour,
        time__minute=current_time.minute,
        user__telegram_user__isnull=False,
    ).select_related("user", "user__telegram_user")

    for habit in habits:
        # Проверяем, нужно ли отправлять напоминание сегодня
        if habit.last_completed:
            days_passed = (now.date() - habit.last_completed.date()).days
            if days_passed < habit.frequency:
                continue

        # Формируем сообщение
        message = (
            f"🔔 <b>Напоминание о привычке</b>\n\n"
            f"💡 <b>Привычка:</b> {habit.action}\n"
            f"⏰ <b>Время:</b> {habit.time.strftime('%H:%M')}\n"
            f"📍 <b>Место:</b> {habit.place}\n"
            f"⏱️ <b>Время на выполнение:</b> {habit.estimated_time} секунд\n"
        )

        if habit.reward:
            message += f"🎁 <b>Вознаграждение:</b> {habit.reward}\n"
        elif habit.related_habit:
            message += f"🌟 <b>Связанная привычка:</b> {habit.related_habit.action}\n"

        # Отправляем уведомление
        chat_id = habit.user.telegram_user.chat_id
        send_telegram_notification.delay(chat_id, message)

    return f"Отправлено напоминаний: {habits.count()}"
