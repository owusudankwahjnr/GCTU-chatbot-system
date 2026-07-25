# project/whatsapp/urls.py
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from . import views

urlpatterns = [
    path('login/', LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('webhook/', views.waapi_webhook, name='waapi_webhook'),
    # path('get-a-chat/', views.get_a_chat_view, name='get_a_chat'),
    # path('chatapp/<str:chat_id>/', views.chat_view, name='chat_detail'),
    path('send_message/<str:chat_id>/', views.send_message, name='send_message'),

]
