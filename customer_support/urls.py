# customer_support/urls.py
from django.urls import path
from .views import add_knowledge_entry_view, add_category_view
from customer_support import views

urlpatterns = [
    path('knowledge/add/', add_knowledge_entry_view, name='add_knowledge_entry'),
    path('knowledge/category/add/', add_category_view, name='add_knowledge_category'),

    path('chat/', views.chat, name='chat_list'),
    path('chat/<str:chat_id>/', views.chat, name='chat'),
    path('chat/end/<str:chat_id>/', views.end_chat_session, name='end_chat'),
    path('superuser/chat/', views.superuser_chat, name='superuser_chat_list'),
    path('superuser/chat/<str:chat_id>/', views.superuser_chat, name='superuser_chat'),
    path('fetch-new-messages/<str:chat_id>/', views.fetch_new_messages, name='fetch_new_messages'),
    path('send-message/', views.send_message_api, name='send_message_api'),
]