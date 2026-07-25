# facebook/fbapi_client.py
import requests
from django.conf import settings
import logging
from .models import Message
from django.db.models import Q
from django.utils import timezone
import json

logger = logging.getLogger(__name__)

FB_GRAPH_API_URL = 'https://graph.facebook.com/v15.0/me/messages'
FB_PAGE_ACCESS_TOKEN = settings.FB_PAGE_ACCESS_TOKEN
FB_PAGE_ID = settings.FB_PAGE_ID


def send_text_message(recipient_id: str, message: str, is_ai_generated: bool = False):
    headers = {
        'Content-Type': 'application/json',
    }

    payload = {
        'messaging_type': 'RESPONSE',
        'recipient': {
            'id': recipient_id
        },
        'message': {
            'text': message
        }
    }

    params = {
        'access_token': FB_PAGE_ACCESS_TOKEN
    }

    try:
        response = requests.post(
            FB_GRAPH_API_URL,
            headers=headers,
            params=params,
            json=payload
        )
        response.raise_for_status()
        resp_data = response.json()
        # Save outgoing message to DB
        Message.objects.create(
            message_id=resp_data.get('message_id'),
            sender_id=FB_PAGE_ID,
            recipient_id=recipient_id,
            is_ai_generated=is_ai_generated,
            text=message,
            timestamp=timezone.now()  # Approximate, as API doesn't return timestamp
        )
        logger.info(f"Message sent successfully to {recipient_id}")
        return resp_data
    except requests.RequestException as e:
        logger.error(f"Error sending message: {str(e)}")
        return {"error": str(e)}


def fetch_messages_from_user(sender_id: str, limit: int = 10):
    """
    Fetch historical messages from the database.
    Since Facebook Graph API only allows fetching the last 20 messages via Conversations API,
    we rely on local DB storage for full history.
    """
    messages = Message.objects.filter(
        Q(sender_id=sender_id, recipient_id=FB_PAGE_ID) |
        Q(sender_id=FB_PAGE_ID, recipient_id=sender_id)
    ).order_by('-timestamp')[:limit]

    return [
        {
            'id': msg.message_id,
            'from': msg.sender_id,
            'to': msg.recipient_id,
            'body': msg.text,
            'type': msg.message_type,
            'timestamp': int(msg.timestamp.timestamp()),
            'attachments': msg.attachments,
        } for msg in messages
    ]