# facebook/urls.py
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from . import views

urlpatterns = [
    path('login/', LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('send-message/', views.send_message_api, name='send_message_api'),
    path('webhook/', views.fb_webhook, name='fb_webhook'),

    # path('chat/', views.chat, name='chat_list'),
    # path('chat/<str:chat_id>/', views.chat, name='chat'),
    # path('chat/end/<str:chat_id>/', views.end_chat_session, name='end_chat'),
    # path('superuser/chat/', views.superuser_chat, name='superuser_chat_list'),
    # path('superuser/chat/<str:chat_id>/', views.superuser_chat, name='superuser_chat'),
    # path('fetch-new-messages/<str:chat_id>/', views.fetch_new_messages, name='fetch_new_messages'),
]