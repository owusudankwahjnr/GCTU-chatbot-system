from django.contrib import admin
from .models import Message
# Register your models here.

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('message_id', 'sender_id', 'recipient_id', 'text', 'message_type', 'timestamp')
    search_fields = ('sender_id', 'recipient_id', 'text')
    list_filter = ('message_type', 'timestamp','is_ai_generated')
    # list_select_related = ('sender_id', 'recipient_id')
    ordering = ('-timestamp',)
    readonly_fields = ('message_id', 'timestamp')