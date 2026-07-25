# customer_support/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from .forms import KnowledgeEntryForm, KnowledgeCategoryForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseForbidden
from django.utils.timezone import localtime
from django.views.decorators.csrf import csrf_exempt
import json
from customer_support.models import CustomerServiceAgent, ChatSession
from whatsapp.models import Message as WhatsAppMessage
from facebook.models import Message as FacebookMessage
from waapi_project.utils.waapi_client import send_text_message as wa_send_text
from facebook.fbapi_client import send_text_message as fb_send_text  # Adjust path if needed
from django.conf import settings
from django.db.models import Q

def add_knowledge_entry_view(request):
    if request.method == 'POST':
        form = KnowledgeEntryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Knowledge entry added successfully.")
            return redirect('add_knowledge_entry')
        else:
            messages.error(request, "❌ Please correct the errors below.")
    else:
        form = KnowledgeEntryForm()

    context = {
        'form': form,
        'page_title': "Add Knowledge Entry",
        'breadcrumb_items': [
            {"label": "Knowledge Base", "url": reverse("add_knowledge_entry")},
            {"label": "Add Entry"}
        ]
    }

    return render(request, 'pages/add-knowledge-entry.html', context)


def add_category_view(request):
    if request.method == "POST":
        form = KnowledgeCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ New category added successfully.")
            return redirect('add_knowledge_entry')
    else:
        form = KnowledgeCategoryForm()

    context = {
        'form': form,
        'page_title': "Add Knowledge Category",
        'breadcrumb_items': [
            {"label": "Knowledge Base", "url": reverse("add_knowledge_entry")},
            {"label": "Add Category"}
        ]
    }

    return render(request, 'pages/add-knowledge-category.html', context)



# customer_support/views.py (update chat view)
@login_required(login_url="login")
def chat(request, chat_id=None):
    try:
        agent = request.user.customerserviceagent
    except CustomerServiceAgent.DoesNotExist:
        return render(request, 'pages/chat_app.html', {'error': 'You are not a registered support agent.'})

    # Get active sessions across all platforms for this agent
    active_sessions = ChatSession.objects.filter(is_active=True, assigned_agent=agent)

    if not chat_id and active_sessions.exists():
        chat_id = active_sessions.first().user_number

    session = active_sessions.filter(user_number=chat_id).first()
    if not session:
        return render(request, 'pages/chat_app.html', {'no_session': True})

    platform = session.app_platform.upper()
    message_list = []

    if platform == 'WHATSAPP':
        full_chat_id = chat_id if '@c.us' in chat_id else f"{chat_id}@c.us"
        messages = WhatsAppMessage.objects.filter(
            Q(from_number=settings.MY_WA_NUMBER, to_number=full_chat_id) |
            Q(from_number=full_chat_id, to_number=settings.MY_WA_NUMBER)
        ).order_by("timestamp")
        message_list = [
            {
                "id": msg.id,
                "body": msg.body,
                "from": msg.from_number == settings.MY_WA_NUMBER,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]
    elif platform == 'FACEBOOK':
        messages = FacebookMessage.objects.filter(
            Q(sender_id=settings.FB_PAGE_ID, recipient_id=chat_id) |
            Q(sender_id=chat_id, recipient_id=settings.FB_PAGE_ID)
        ).order_by("timestamp")
        message_list = [
            {
                "id": msg.id,
                "body": msg.text,
                "from": msg.sender_id == settings.FB_PAGE_ID,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]
    else:
        return render(request, 'pages/chat_app.html', {'error': 'Unknown platform.'})

    # Contacts across platforms
    contacts = [s.user_number for s in active_sessions]
    print("Contacts:", contacts)
    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
        'platform': platform.lower(),
        'chat_id': chat_id,  # Added for JavaScript
        'admin_url': reverse('admin:index')
    }
    return render(request, 'pages/chat_app.html', context)


@login_required(login_url="login")
def fetch_new_messages(request, chat_id):
    session = ChatSession.objects.filter(user_number=chat_id).first()
    if not session:
        return JsonResponse({"error": "Session not found"}, status=404)

    platform = session.app_platform.upper()
    last_id = request.GET.get("last_id")
    message_data = []

    if platform == 'WHATSAPP':
        full_chat_id = chat_id if '@c.us' in chat_id else f"{chat_id}@c.us"
        messages = WhatsAppMessage.objects.filter(
            Q(from_number=settings.MY_WA_NUMBER, to_number=full_chat_id) |
            Q(from_number=full_chat_id, to_number=settings.MY_WA_NUMBER)
        ).order_by("timestamp")
        if last_id:
            messages = messages.filter(id__gt=last_id)
        message_data = [
            {
                "id": msg.id,
                "body": msg.body,
                "from": msg.from_number == settings.MY_WA_NUMBER,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]
    elif platform == 'FACEBOOK':
        messages = FacebookMessage.objects.filter(
            Q(sender_id=settings.FB_PAGE_ID, recipient_id=chat_id) |
            Q(sender_id=chat_id, recipient_id=settings.FB_PAGE_ID)
        ).order_by("timestamp")
        if last_id:
            messages = messages.filter(id__gt=last_id)
        message_data = [
            {
                "id": msg.id,
                "body": msg.text,
                "from": msg.sender_id == settings.FB_PAGE_ID,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]

    return JsonResponse({"messages": message_data})

@login_required(login_url="login")
def end_chat_session(request, chat_id):
    chat_session = get_object_or_404(ChatSession, user_number=chat_id, is_active=True)
    if chat_session.assigned_agent and chat_session.assigned_agent.user != request.user:
        return HttpResponseForbidden("You are not allowed to end this chat session.")
    chat_session.end_chat()
    return redirect('chat_list')

@user_passes_test(lambda u: u.is_superuser, login_url="login")
def superuser_chat(request, chat_id=None):
    all_sessions = ChatSession.objects.all()
    if not chat_id and all_sessions.exists():
        chat_id = all_sessions.first().user_number

    session = all_sessions.filter(user_number=chat_id).first()
    if not session:
        return render(request, 'pages/superuser_chat.html', {'no_session': True, 'is_superuser': True})

    platform = session.app_platform.upper()
    message_list = []

    if platform == 'WHATSAPP':
        full_chat_id = chat_id if '@c.us' in chat_id else f"{chat_id}@c.us"
        messages = WhatsAppMessage.objects.filter(
            Q(from_number=settings.MY_WA_NUMBER, to_number=full_chat_id) |
            Q(from_number=full_chat_id, to_number=settings.MY_WA_NUMBER)
        ).order_by("timestamp")
        message_list = [
            {
                "id": msg.id,
                "body": msg.body,
                "from": msg.from_number == settings.MY_WA_NUMBER,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]
    elif platform == 'FACEBOOK':
        messages = FacebookMessage.objects.filter(
            Q(sender_id=settings.FB_PAGE_ID, recipient_id=chat_id) |
            Q(sender_id=chat_id, recipient_id=settings.FB_PAGE_ID)
        ).order_by("timestamp")
        message_list = [
            {
                "id": msg.id,
                "body": msg.text,
                "from": msg.sender_id == settings.FB_PAGE_ID,
                "timestamp": localtime(msg.timestamp).strftime("%I:%M %p, %b %d"),
            }
            for msg in messages
        ]

    contacts = list(set([s.user_number for s in all_sessions]))

    context = {
        'messages': message_list,
        'contacts': contacts,
        'current_chat': chat_id,
        'is_superuser': True,
        'session': session,
        # 'last_message': message_list[-1] if message_list else None,
        'admin_url': reverse('admin:index')
    }
    return render(request, 'pages/superuser_chat.html', context)

# customer_support/views.py (updated send_message_api)
@csrf_exempt
def send_message_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            recipient = data.get('recipient_id') or data.get('phone')
            message = data.get('message')
            if not recipient or not message:
                return JsonResponse({'error': 'Recipient or message missing'}, status=400)

            # Detect platform from ChatSession
            session = ChatSession.objects.filter(user_number=recipient, is_active=True).first()
            if not session:
                return JsonResponse({'error': 'No active session found'}, status=404)

            platform = session.app_platform.upper()
            if platform == 'WHATSAPP':
                full_chat_id = recipient if '@c.us' in recipient else f"{recipient}@c.us"
                result = wa_send_text(full_chat_id, message)
            elif platform == 'FACEBOOK':
                result = fb_send_text(recipient, message)
            else:
                return JsonResponse({'error': 'Unknown platform'}, status=400)

            if 'error' in result:
                return JsonResponse({'error': result['error']}, status=500)

            return JsonResponse({'status': 'success', 'message_id': result.get('message_id')})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'Only POST allowed'}, status=405)


