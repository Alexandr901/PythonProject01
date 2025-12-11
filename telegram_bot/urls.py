from django.urls import path

from .views import set_webhook, telegram_webhook

urlpatterns = [
    path("webhook/", telegram_webhook, name="telegram-webhook"),
    path("set-webhook/", set_webhook, name="set-webhook"),
]
