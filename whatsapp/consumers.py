import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils.timezone import localtime


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Delay loading settings until Django is ready
        from django.conf import settings
        self.my_wa_number = settings.MY_WA_NUMBER

        self.chat_id = self.scope['url_route']['kwargs']['chat_id']
        self.room_group_name = f"chat_{self.chat_id}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get('message', '').strip()
        if not message:
            return

        # Save to DB
        msg_obj = await self.save_message(message)

        # Broadcast to group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': msg_obj.body,
                'timestamp': localtime(msg_obj.timestamp).strftime("%I:%M %p, %b %d"),
                'from_me': msg_obj.from_number == self.my_wa_number,
            }
        )

    async def chat_message(self, event):
        # Send message event to WebSocket
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'timestamp': event['timestamp'],
            'from_me': event['from_me'],
        }))

    @database_sync_to_async
    def save_message(self, message):
        # Delay model import until Django apps are ready
        from django.conf import settings
        from .models import Message

        return Message.objects.create(
            from_number=settings.MY_WA_NUMBER,
            to_number=self.chat_id,
            body=message,
        )
