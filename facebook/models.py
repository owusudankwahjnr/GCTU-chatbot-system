# facebook/models.py
from django.db import models
from django.utils import timezone


class Message(models.Model):
    message_id = models.CharField(max_length=255, unique=True, blank=True, null=True)
    sender_id = models.CharField(max_length=255)  # Sender's PSID
    recipient_id = models.CharField(max_length=255)  # Recipient's Page ID or PSID
    text = models.TextField(blank=True, null=True)  # Message text
    is_ai_generated = models.BooleanField(default=False)
    message_type = models.CharField(max_length=50, default='text')  # e.g., 'text', 'attachment'
    timestamp = models.DateTimeField(default=timezone.now)
    attachments = models.JSONField(blank=True, null=True)  # JSON for attachments if any
    quick_reply = models.CharField(max_length=255, blank=True, null=True)  # Quick reply payload

    def __str__(self):
        return f"Message from {self.sender_id} to {self.recipient_id} - {self.text[:20]}"