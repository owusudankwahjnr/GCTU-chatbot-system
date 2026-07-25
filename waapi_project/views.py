from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.timezone import localtime, now
from datetime import timedelta, datetime
import calendar
import json
from django.db.models import Avg, Count, ExpressionWrapper, F, DurationField
from django.views.decorators.csrf import csrf_exempt

from customer_support.models import CustomerServiceAgent, ChatSession
from whatsapp.models import Message as WhatsAppMessage
from facebook.models import Message as FacebookMessage
from django.db.models.functions import TruncDate, TruncHour, TruncMonth
import math
from django.conf import settings

@login_required(login_url="login")
def home(request):
    return render(request, 'pages/index.html')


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


@login_required(login_url="login")
def admin_dashboard(request):
    # Handle date range filter
    range_param = request.GET.get('range', 'month')
    today = now().date()
    current_time = now()

    if range_param == 'today':
        start_date = today
        end_date = today + timedelta(days=1)
        chart_labels = [today.strftime("%H:00") for _ in range(24)]
        chart_data = [0] * 24
    elif range_param == 'week':
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=7)
        chart_labels = [(start_date + timedelta(days=i)).strftime("%b %d") for i in range(7)]
        chart_data = [0] * 7
    elif range_param == 'year':
        start_date = today.replace(month=1, day=1)
        end_date = today.replace(month=12, day=31) + timedelta(days=1)
        chart_labels = [calendar.month_name[i] for i in range(1, 13)]
        chart_data = [0] * 12
    else:  # month
        start_date = today.replace(day=1)
        end_date = (start_date + timedelta(days=32)).replace(day=1)
        days_in_month = (end_date - start_date).days
        chart_labels = [(start_date + timedelta(days=i)).strftime("%b %d") for i in range(days_in_month)]
        chart_data = [0] * days_in_month

    # Populate chart_data with actual chat counts
    chats = ChatSession.objects.filter(
        started_at__gte=start_date,
        started_at__lt=end_date
    ).annotate(
        date=TruncDate('started_at')
    ).values('date').annotate(count=Count('id')).order_by('date')

    if range_param == 'today':
        chats_by_hour = ChatSession.objects.filter(
            started_at__gte=start_date,
            started_at__lt=end_date
        ).annotate(
            hour=TruncHour('started_at')
        ).values('hour').annotate(count=Count('id')).order_by('hour')
        for chat in chats_by_hour:
            hour_idx = chat['hour'].hour
            chart_data[hour_idx] = chat['count']
    elif range_param == 'year':
        chats_by_month = ChatSession.objects.filter(
            started_at__gte=start_date,
            started_at__lt=end_date
        ).annotate(
            month=TruncMonth('started_at')
        ).values('month').annotate(count=Count('id')).order_by('month')
        for chat in chats_by_month:
            month_idx = chat['month'].month - 1
            chart_data[month_idx] = chat['count']
    else:
        for chat in chats:
            day_idx = (chat['date'] - start_date).days
            if day_idx < len(chart_data):  # Prevent index out of range
                chart_data[day_idx] = chat['count']

    # Chats Today
    chats_today = ChatSession.objects.filter(
        started_at__date=today
    ).count()

    # Chats Today Growth
    last_month_today = today - timedelta(days=30)
    chats_today_last_month = ChatSession.objects.filter(
        started_at__date=last_month_today
    ).count()
    chats_today_growth = (
                (chats_today - chats_today_last_month) / chats_today_last_month * 100) if chats_today_last_month else 0

    # Chats Today Trend
    chats_today_trend = []
    for i in range(4, -1, -1):
        hour_start = current_time - timedelta(hours=i)
        hour_end = hour_start + timedelta(hours=1)
        count = ChatSession.objects.filter(
            started_at__gte=hour_start,
            started_at__lt=hour_end
        ).count()
        chats_today_trend.append(count)

    # Chats This Month
    month_start = today.replace(day=1)
    chats_month = ChatSession.objects.filter(
        started_at__gte=month_start
    ).count()

    # Chats This Month Growth
    last_month_start = (month_start - timedelta(days=1)).replace(day=1)
    last_month_end = month_start
    chats_month_last_month = ChatSession.objects.filter(
        started_at__gte=last_month_start,
        started_at__lt=last_month_end
    ).count()
    chats_month_growth = (
                (chats_month - chats_month_last_month) / chats_month_last_month * 100) if chats_month_last_month else 0

    # Chats This Month Trend
    chats_month_trend = []
    for i in range(4, -1, -1):
        day = today - timedelta(days=i)
        count = ChatSession.objects.filter(
            started_at__date=day
        ).count()
        chats_month_trend.append(count)

    # Active Agents
    active_agents = CustomerServiceAgent.objects.filter(is_available=True).count()

    # Active Agents Growth
    last_month_active = CustomerServiceAgent.objects.filter(
        is_available=True,
        updated_at__date__lte=last_month_today
    ).count()
    active_agents_growth = ((active_agents - last_month_active) / last_month_active * 100) if last_month_active else 0

    # Active Agents Trend
    active_agents_trend = [active_agents] * 5  # Simplified

    # Average Chat Duration
    avg_duration = ChatSession.objects.filter(
        is_active=False,
        ended_at__isnull=False
    ).annotate(
        duration=ExpressionWrapper(
            F('ended_at') - F('started_at'),
            output_field=DurationField()
        )
    ).aggregate(avg_duration=Avg('duration'))
    avg_chat_duration = round(avg_duration['avg_duration'].total_seconds() / 60, 2) if avg_duration[
        'avg_duration'] else 0

    # Average Chat Duration Growth
    last_month_avg_duration = ChatSession.objects.filter(
        is_active=False,
        ended_at__isnull=False,
        ended_at__date__lte=last_month_today
    ).annotate(
        duration=ExpressionWrapper(
            F('ended_at') - F('started_at'),
            output_field=DurationField()
        )
    ).aggregate(avg_duration=Avg('duration'))
    last_month_avg_chat_duration = round(last_month_avg_duration['avg_duration'].total_seconds() / 60, 2) if \
    last_month_avg_duration['avg_duration'] else 0
    avg_chat_duration_growth = ((avg_chat_duration - last_month_avg_chat_duration) / last_month_avg_chat_duration * 100) if last_month_avg_chat_duration else 0

    # Average Chat Duration Trend
    avg_chat_duration_trend = []
    for i in range(4, -1, -1):
        day = today - timedelta(days=i)
        day_avg = ChatSession.objects.filter(
            is_active=False,
            ended_at__isnull=False,
            ended_at__date=day
        ).annotate(
            duration=ExpressionWrapper(
                F('ended_at') - F('started_at'),
                output_field=DurationField()
            )
        ).aggregate(avg_duration=Avg('duration'))
        day_avg_minutes = round(day_avg['avg_duration'].total_seconds() / 60, 2) if day_avg['avg_duration'] else 0
        avg_chat_duration_trend.append(day_avg_minutes)

    # Agent Status
    available_agents = CustomerServiceAgent.objects.filter(is_available=True).count()
    busy_agents = ChatSession.objects.filter(
        is_active=True,
        assigned_agent__isnull=False
    ).values('assigned_agent').distinct().count()
    offline_agents = CustomerServiceAgent.objects.filter(is_available=False).count() - busy_agents

    # AI vs Human Replies
    wa_ai_replies = WhatsAppMessage.objects.filter(
        from_number=settings.MY_WA_NUMBER,
        is_ai_generated=True,
        timestamp__gte=start_date,
        timestamp__lt=end_date
    ).count()
    wa_human_replies = WhatsAppMessage.objects.filter(
        from_number=settings.MY_WA_NUMBER,
        is_ai_generated=False,
        timestamp__gte=start_date,
        timestamp__lt=end_date
    ).count()
    fb_ai_replies = FacebookMessage.objects.filter(
        sender_id=settings.FB_PAGE_ID,
        is_ai_generated=True,
        timestamp__gte=start_date,
        timestamp__lt=end_date
    ).count()
    fb_human_replies = FacebookMessage.objects.filter(
        sender_id=settings.FB_PAGE_ID,
        is_ai_generated=False,
        timestamp__gte=start_date,
        timestamp__lt=end_date
    ).count()

    total_ai_replies = wa_ai_replies + fb_ai_replies
    total_human_replies = wa_human_replies + fb_human_replies
    total_replies = total_ai_replies + total_human_replies
    ai_reply_percentage = (total_ai_replies / total_replies * 100) if total_replies else 0
    human_reply_percentage = (total_human_replies / total_replies * 100) if total_replies else 0

    # Recent Chat Sessions
    recent_sessions = ChatSession.objects.all().order_by('-started_at')[:10]

    # Recent Events
    recent_events = ChatSession.objects.order_by('-started_at')[:5].select_related('assigned_agent').values(
        'id', 'user_number', 'user_name', 'started_at', 'app_platform'
    )
    events_data = []
    for event in recent_events:
        event_date = event['started_at'].date()
        events_data.append({
            'date': event_date,
            'time': event['started_at'],
            'user_number': event['user_name'] or event['user_number'],
            'app_platform': event['app_platform'].capitalize(),
            'is_today': event_date == today
        })

    context = {
        'chats_today': chats_today,
        'chats_today_growth': chats_today_growth,
        'chats_today_trend': json.dumps(chats_today_trend),
        'chats_month': chats_month,
        'chats_month_growth': chats_month_growth,
        'chats_month_trend': json.dumps(chats_month_trend),
        'active_agents': active_agents,
        'active_agents_growth': active_agents_growth,
        'active_agents_trend': json.dumps(active_agents_trend),
        'avg_chat_duration': avg_chat_duration,
        'avg_chat_duration_growth': avg_chat_duration_growth,
        'avg_chat_duration_trend': json.dumps(avg_chat_duration_trend),
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'available_agents': available_agents,
        'busy_agents': busy_agents,
        'offline_agents': offline_agents,
        'ai_replies': total_ai_replies,
        'human_replies': total_human_replies,
        'ai_reply_percentage': round(ai_reply_percentage, 1),
        'human_reply_percentage': round(human_reply_percentage, 1),
        'recent_sessions': recent_sessions,
        'recent_events': events_data,
    }

    # Calculate total agents
    total_agents = context['available_agents'] + context['busy_agents'] + context['offline_agents']

    # Calculate percentages with decimal precision
    if total_agents > 0:
        context['available_percentage'] = math.floor((context['available_agents'] / total_agents) * 100)
        context['busy_percentage'] = math.floor((context['busy_agents'] / total_agents) * 100)
        context['offline_percentage'] = math.floor((context['offline_agents'] / total_agents) * 100)
    else:
        context['available_percentage'] = 0
        context['busy_percentage'] = 0
        context['offline_percentage'] = 0

    return render(request, 'pages/admin-dashboard.html', context)


def custom_404_view(request, exception):
    return render(request, "pages/404.html", status=404)