# project/whatsapp/views.py
from itertools import chain
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
import requests
from django.conf import settings
import json
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt

from customer_support.models import CustomerServiceAgent, ChatSession
from .models import Message
import logging

from waapi_project.utils.supportAgent import chat_with_user
from waapi_project.utils.waapi_client import fetch_messages_from_chat, send_text_message
from django.utils.timezone import localtime


logger = logging.getLogger(__name__)
MY_WA_NUMBER = settings.MY_WA_NUMBER

# class CustomLogoutView(LogoutView):
#     next_page = 'login'  # or reverse_lazy('login')

def logout_view(request):
    logout(request)
    return redirect('login')

def send_message_to_user(phone_number, message):
    # url = f"https://waapi.app/api/v1/instances/{settings.WAAPI_INSTANCE_ID}/client/action/send-message"
    url = f'https://api.ultramsg.com/{settings.WAAPI_INSTANCE_ID}/messages/chat'
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "Authorization": f"Bearer {settings.WAAPI_API_TOKEN}",
    }

    if  '@c.us' not in phone_number:
        chat_id = f"{phone_number}@c.us"

    else:
        chat_id = phone_number

    data = {
        "to": chat_id,
        "body": message,
        "type": "text",
        'token': settings.WAAPI_API_TOKEN
    }

    # payload = f"token={settings.WAAPI_API_TOKEN}&to={phone_number}&body={message}"
    # payload = payload.encode('utf8').decode('iso-8859-1')

    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": "Failed to send message", "details": response.text}
    except Exception as e:
        print(e)
        return {"error": "Request failed", "details": str(e)}


@csrf_exempt  # Optional: only if CSRF token is not handled in JS
def send_message_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone = data.get('phone')  # phone should be passed from JS
            message = data.get('message')

            if not phone or not message:
                return JsonResponse({'error': 'Phone or message missing'}, status=400)

            result = send_message_to_user(phone, message)
            return JsonResponse(result)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

    return JsonResponse({'error': 'Only POST allowed'}, status=405)



@csrf_exempt
def waapi_webhook(request):

    try:
        payload = json.loads(request.body)
        logger.info(f"Incoming Webhook Data: {payload}")
        event = payload.get("event_type")
        # print(payload)
        if event != "message_create" and event != "message_received":
            return JsonResponse({"status": "ignored"}, status=200)

        # message_data = payload.get("data", {}).get("message", {})
        message_data = payload.get("data", {})
        message_id = message_data.get("id", {})

        if not message_id:
            logger.warning("Message received without a valid ID")
            return JsonResponse({"error": "Missing message ID"}, status=400)

        ref_id = payload.get("referenceId")
        is_ai_generated = ref_id == "ai-generated"
        print(is_ai_generated)
        print(message_data.get("referenceId"))
        # Prevent duplicates
        _, created = Message.objects.get_or_create(
            message_id=message_id,
            defaults={
                "from_number": message_data.get("from", ""),
                "to_number": message_data.get("to", ""),
                "body": message_data.get("body", ""),
                "message_type": message_data.get("type", ""),
                "is_forwarded": message_data.get("isForwarded", False),
                "is_starred": message_data.get("isStarred", False),
                "is_ephemeral": message_data.get("isEphemeral", False),
                "ack": 0,
                "is_ai_generated": is_ai_generated,
                "device_type": message_data.get("deviceType", ""),
                "from_me": message_data.get("fromMe", False),
                "is_status": message_data.get("isStatus", False),
                "is_quoted": message_data.get("hasQuotedMsg", False),
                # Optionally add: "timestamp": datetime.fromtimestamp(message_data.get("timestamp", now().timestamp()))
            }
        )

        logger.info(f"{'Created' if created else 'Skipped'} message: {message_id}")
        # print(payload)
        # Respond only to new incoming user messages (not status updates or messages from self)
        if created and not message_data.get("from_me", False) and not message_data.get("is_status", False):
            question = message_data.get("body", "")
            if question:
                number = message_data.get("from", "")
                print(number)
                if number != MY_WA_NUMBER:
                    # get chat session with user and send response
                    # ChatSession.objects.ge
                    response = chat_with_user(question, number)
                    if response:
                        send_text_message(number, response, reference_id='ai-generated')

        return JsonResponse({"status": "success"}, status=200)

    except json.JSONDecodeError:
        logger.exception("JSON Decode Error")
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    except Exception as e:
        logger.exception("Unexpected error")
        return JsonResponse({"error": str(e)}, status=500)




@csrf_exempt
def get_a_chat_view(request):
    if request.method == "POST":
        try:
            # Parse the incoming JSON body to get the chat_id
            data = json.loads(request.body)
            phone_number = data.get('chat_id')  # Get the chat_id from the body

            if not phone_number:
                logger.error("chat_id is missing in the request body.")
                return JsonResponse({"error": "chat_id is required"}, status=400)

            logger.info(f"Fetching messages for chat_id: {phone_number}")

            # Call the function to fetch messages for this chat
            messages = fetch_messages_from_chat(phone_number)

            # Check if the response contains an error
            if 'error' in messages:
                logger.error(f"Error fetching messages: {messages['error']}")
                return JsonResponse(messages, status=500)

            logger.info(f"Fetched messages successfully for chat_id: {phone_number}")

            # Return the messages in the response
            return JsonResponse({"messages": messages}, status=200)

        except json.JSONDecodeError as e:
            logger.error(f"JSON Decode Error: {str(e)}")
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return JsonResponse({"error": "Internal server error", "details": str(e)}, status=500)

    # Return error if method is not POST
    logger.error("Invalid method. Expected POST.")
    return JsonResponse({"error": "Invalid method"}, status=405)







def send_message(request, chat_id):
    if request.method == 'POST':
        message_body = request.POST.get('message', '').strip()

        # If the message is not empty, save it in the database
        if message_body:
            result = send_message_to_user(chat_id, message_body)
            return redirect('chat_detail', chat_id=chat_id)
        else:
            # Optionally, you can send a message or an error message if the input is empty.
            return redirect('chat_detail', chat_id=chat_id)

    return redirect('chat_detail', chat_id=chat_id)  # In case of non-POST requests



@login_required(login_url="login")
def chat(request, chat_id=None):
    # Get current logged-in user as agent
    try:
        agent = request.user.customerserviceagent
    except CustomerServiceAgent.DoesNotExist:
        return render(request, 'pages/chat_app.html', {'error': 'You are not a registered support agent.'})

    # Get all active chat sessions for the current agent
    active_sessions = ChatSession.objects.filter(is_active=True, assigned_agent=agent)

    if not chat_id and active_sessions.exists():
        # Default to first chat if no chat_id is provided
        chat_id = active_sessions.first().user_number

    session = active_sessions.filter(user_number=chat_id).first()

    if not session:
        # Redirect to chat list view if no valid session
        context = {
            "no_session": True
        }
        return render(request, 'pages/chat_app.html', context)
    # full_chat_id = f"{chat_id}@c.us"
    full_chat_id = chat_id

    # Fetch messages between MY_WA_NUMBER and the contact
    messages = Message.objects.filter(
        Q(from_number=MY_WA_NUMBER, to_number=full_chat_id) |
        Q(from_number=full_chat_id, to_number=MY_WA_NUMBER)
    ).order_by("timestamp")


    message_list = [
        {
            "id": msg.id,
            "body": msg.body,
            "from": msg.from_number == MY_WA_NUMBER,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]

    # Show only the contacts from active sessions assigned to this agent
    contacts = [s.user_number for s in active_sessions]

    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
        'last_message': messages[-1] if messages else None,  # Get the last message for display
    }
    return render(request, 'pages/chat_app.html', context)


@login_required(login_url="login")
def fetch_new_messages(request, chat_id):
    last_id = request.GET.get("last_id")
    messages = Message.objects.filter(
        Q(from_number=chat_id, to_number=MY_WA_NUMBER) |
        Q(from_number=MY_WA_NUMBER, to_number=chat_id)
    ).order_by("timestamp")

    if last_id:
        messages = messages.filter(id__gt=last_id)

    message_data = [
        {
            "id": msg.id,
            "body": msg.body,
            "from": msg.from_number == MY_WA_NUMBER,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]
    return JsonResponse({"messages": message_data})



@login_required(login_url="login")
def end_chat_session(request, chat_id):
    full_chat_id = chat_id
    chat_session = get_object_or_404(ChatSession, user_number=full_chat_id, is_active=True)

    if chat_session.assigned_agent and chat_session.assigned_agent.user != request.user:
        return HttpResponseForbidden("You are not allowed to end this chat session.")

    chat_session.end_chat()
    return redirect('chat_list')  # Replace with your actual chat home view name




@user_passes_test(lambda u: u.is_superuser, login_url="login")
def superuser_chat(request, chat_id=None):
    # Get all chat sessions (active or inactive)
    all_sessions = ChatSession.objects.all()

    if not chat_id and all_sessions.exists():
        # Default to first chat if no chat_id is provided
        chat_id = all_sessions.first().user_number

    session = all_sessions.filter(user_number=chat_id).first()

    if not session:
        # Show empty state if no sessions exist
        context = {
            "no_session": True,
            "is_superuser": True
        }
        return render(request, 'pages/superuser_chat.html', context)

    full_chat_id = chat_id

    # Fetch messages for the selected chat
    messages = Message.objects.filter(
        Q(from_number=MY_WA_NUMBER, to_number=full_chat_id) |
        Q(from_number=full_chat_id, to_number=MY_WA_NUMBER)
    ).order_by("timestamp")

    message_list = [
        {
            "id": msg.id,
            "body": msg.body,
            "from": msg.from_number == MY_WA_NUMBER,
            "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
        }
        for msg in messages
    ]
    # contacts = []
    # List all chat session user numbers as contacts
    contacts = [s.user_number for s in all_sessions]

    contacts = list(set(contacts))

    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
        'is_superuser': True,
        'last_message': messages[-1] if messages else None,
        'session': session  # Pass session for superuser-specific info
    }
    return render(request, 'pages/superuser_chat.html', context)