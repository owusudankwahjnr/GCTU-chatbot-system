# project/whatsapp/admin.py
from django.contrib import admin
from .models import Message


# Register the Message model using decorator
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('message_id', 'from_number', 'to_number', 'body', 'is_ai_generated','message_type', 'timestamp', 'is_forwarded', 'is_starred', 'ack', 'device_type', 'from_me', 'is_status')
    search_fields = ('message_id', 'from_number', 'to_number', 'body')
    list_filter = ('message_type', 'is_forwarded', 'is_starred', 'from_me', 'is_status','is_ai_generated')



