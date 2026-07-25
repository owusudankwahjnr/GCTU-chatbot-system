# facebook/views.py
from itertools import chain
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
import requests
from django.conf import settings
import json
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
# import datetime.datetime
from django.utils import timezone
from customer_support.models import CustomerServiceAgent, ChatSession
from .models import Message
import logging
from .supportAgent import chat_with_user
from .fbapi_client import send_text_message
from django.utils.timezone import localtime
import hmac
import hashlib


logger = logging.getLogger(__name__)
FB_PAGE_ID = settings.FB_PAGE_ID  # Add to settings
FB_APP_SECRET = settings.FB_APP_SECRET


def logout_view(request):
    logout(request)
    return redirect('login')


@csrf_exempt
@require_http_methods(['POST'])
def send_message_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            recipient_id = data.get('recipient_id')
            message = data.get('message')

            if not recipient_id or not message:
                return JsonResponse({'error': 'Recipient ID or message missing'}, status=400)

            result = send_text_message(recipient_id, message)
            return JsonResponse(result)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

    return JsonResponse({'error': 'Only POST allowed'}, status=405)


def verify_request_signature(request):
    """
    Validate the webhook payload signature using HMAC SHA256.
    """
    signature = request.META.get('HTTP_X_HUB_SIGNATURE_256')
    if not signature:
        logger.warning("No X-Hub-Signature-256 header found.")
        return False

    elements = signature.split('=')
    if len(elements) != 2 or elements[0] != 'sha256':
        logger.warning("Invalid signature format.")
        return False

    signature_hash = elements[1]
    expected_hash = hmac.new(
        FB_APP_SECRET.encode('utf-8'),
        request.body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature_hash, expected_hash):
        logger.error("Signature mismatch.")
        return False

    return True


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def fb_webhook(request):
    if request.method == 'GET':
        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')

        if mode == 'subscribe' and token == settings.FB_VERIFY_TOKEN:
            logger.info("Webhook verified successfully.")
            print(challenge)
            print("Webhook verified successfully.")
            return HttpResponse(challenge, status=200)
        else:
            logger.warning("Webhook verification failed.")
            return HttpResponse('Invalid verification token', status=403)

    if request.method == 'POST':
        # Validate signature
        if not verify_request_signature(request):
            return HttpResponse('Signature validation failed', status=403)

        try:
            data = json.loads(request.body.decode('utf-8'))
            if data.get('object') == 'page':
                print(data)
                for entry in data['entry']:
                    for messaging_event in entry.get('messaging', []):
                        if 'message' in messaging_event:
                            sender_id = messaging_event['sender']['id']
                            recipient_id = messaging_event['recipient']['id']
                            message_text = messaging_event['message'].get('text')
                            message_id = messaging_event['message'].get('mid')
                            timestamp_ms = messaging_event.get('timestamp')
                            attachments = messaging_event['message'].get('attachments')
                            quick_reply = messaging_event['message'].get('quick_reply', {}).get('payload')

                            if sender_id == FB_PAGE_ID:
                                # This is an echo of our own message, perhaps handle differently
                                continue

                            # Save incoming message
                            msg, created = Message.objects.get_or_create(
                                message_id=message_id,
                                defaults={
                                    'sender_id': sender_id,
                                    'recipient_id': recipient_id,
                                    'text': message_text,
                                    'timestamp': timezone.datetime.fromtimestamp(timestamp_ms / 1000) if timestamp_ms else timezone.now(),
                                    'attachments': attachments,
                                    'quick_reply': quick_reply,
                                }
                            )

                            if created:
                                response = chat_with_user(message_text, sender_id)
                                if response:
                                    send_text_message(sender_id, response, is_ai_generated=True)

            return HttpResponse('EVENT_RECEIVED', status=200)
        except Exception as e:
            logger.error(f"Error processing webhook: {str(e)}")
            return JsonResponse({'error': str(e)}, status=400)
        else:
            # Not a page event
            return HttpResponse(status=404)


@login_required(login_url="login")
def chat(request, chat_id=None):
    try:
        agent = request.user.customerserviceagent
    except CustomerServiceAgent.DoesNotExist:
        return render(request, 'pages/chat_app.html', {'error': 'You are not a registered support agent.'})

    active_sessions = ChatSession.objects.filter(is_active=True, assigned_agent=agent, app_platform='facebook')

    if not chat_id and active_sessions.exists():
        chat_id = active_sessions.first().user_number

    session = active_sessions.filter(user_number=chat_id).first()

    if not session:
        context = {"no_session": True}
        return render(request, 'pages/chat_app.html', context)

    messages = Message.objects.filter(
        Q(sender_id=FB_PAGE_ID, recipient_id=chat_id) |
        Q(sender_id=chat_id, recipient_id=FB_PAGE_ID)
    ).order_by("timestamp")

    message_list = [
        {
            "id": msg.id,
            "body": msg.text,
            "from": msg.sender_id == FB_PAGE_ID,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]

    contacts = [s.user_id for s in active_sessions]

    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
    }
    return render(request, 'pages/chat_app.html', context)


@login_required(login_url="login")
def fetch_new_messages(request, chat_id):
    last_id = request.GET.get("last_id")
    messages = Message.objects.filter(
        Q(sender_id=chat_id, recipient_id=FB_PAGE_ID) |
        Q(sender_id=FB_PAGE_ID, recipient_id=chat_id)
    ).order_by("timestamp")

    if last_id:
        messages = messages.filter(id__gt=last_id)

    message_data = [
        {
            "id": msg.id,
            "body": msg.text,
            "from": msg.sender_id == FB_PAGE_ID,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]
    return JsonResponse({"messages": message_data})


@login_required(login_url="login")
def end_chat_session(request, chat_id):
    chat_session = get_object_or_404(ChatSession, user_id=chat_id, platform='facebook', is_active=True)

    if chat_session.assigned_agent and chat_session.assigned_agent.user != request.user:
        return HttpResponseForbidden("You are not allowed to end this chat session.")

    chat_session.end_chat()
    return redirect('chat_list')  # Adjust as needed


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def superuser_chat(request, chat_id=None):
    all_sessions = ChatSession.objects.filter(app_platform='facebook')

    if not chat_id and all_sessions.exists():
        chat_id = all_sessions.first().user_number

    session = all_sessions.filter(user_number=chat_id).first()

    if not session:
        context = {
            "no_session": True,
            "is_superuser": True
        }
        return render(request, 'pages/superuser_chat.html', context)

    messages = Message.objects.filter(
        Q(sender_id=FB_PAGE_ID, recipient_id=chat_id) |
        Q(sender_id=chat_id, recipient_id=FB_PAGE_ID)
    ).order_by("timestamp")

    message_list = [
        {
            "id": msg.id,
            "body": msg.text,
            "from": msg.sender_id == FB_PAGE_ID,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]

    contacts = list(set([s.user_id for s in all_sessions]))

    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
        'is_superuser': True,
        'session': session
    }
    return render(request, 'pages/superuser_chat.html', context)