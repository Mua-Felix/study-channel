"""
SmartLearn Live Class WebSocket Consumer
=========================================
Handles all real-time communication for live video classes:
  - WebRTC signaling (offer / answer / ICE candidates)
  - Live chat with sender role badges
  - Hand raise / lower with host acknowledgement
  - Host controls (mute participant, mute all, end class)
  - Screen share events
  - Participant join/leave events
  - Auto-attendance tracking (duration per student)
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class LiveClassConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group = f"liveclass_{self.room_id}"
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group, self.channel_name)
        await self.accept()

        # Record join time in DB
        await self.on_join()

        # Notify everyone else
        await self.channel_layer.group_send(self.room_group, {
            'type': 'user_joined',
            'user_id': str(self.user.id),
            'name': self.user.get_full_name() or self.user.username,
            'role': self.user.role,
            'channel': self.channel_name,
        })

    async def disconnect(self, close_code):
        await self.channel_layer.group_send(self.room_group, {
            'type': 'user_left',
            'user_id': str(self.user.id),
            'name': self.user.get_full_name() or self.user.username,
        })
        await self.channel_layer.group_discard(self.room_group, self.channel_name)
        await self.on_leave()

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        t = data.get('type')

        # WebRTC signaling
        if t == 'webrtc_offer':
            await self.channel_layer.group_send(self.room_group, {
                'type': 'webrtc_signal',
                'signal_type': 'offer',
                'sdp': data.get('sdp'),
                'from_user': str(self.user.id),
                'from_name': self.user.get_full_name(),
                'target': data.get('target'),
            })

        elif t == 'webrtc_answer':
            await self.channel_layer.group_send(self.room_group, {
                'type': 'webrtc_signal',
                'signal_type': 'answer',
                'sdp': data.get('sdp'),
                'from_user': str(self.user.id),
                'target': data.get('target'),
            })

        elif t == 'webrtc_ice':
            await self.channel_layer.group_send(self.room_group, {
                'type': 'webrtc_signal',
                'signal_type': 'ice',
                'candidate': data.get('candidate'),
                'from_user': str(self.user.id),
                'target': data.get('target'),
            })

        # Chat message
        elif t == 'chat_message':
            msg = data.get('message', '').strip()
            if msg:
                await self.save_chat_message(msg)
                await self.channel_layer.group_send(self.room_group, {
                    'type': 'chat_message',
                    'message': msg,
                    'sender_id': str(self.user.id),
                    'sender_name': self.user.get_full_name() or self.user.username,
                    'sender_role': self.user.role,
                    'timestamp': timezone.now().strftime('%H:%M'),
                })

        # Hand raise
        elif t == 'hand_raise':
            raised = data.get('raised', True)
            await self.save_hand_raise(raised)
            await self.channel_layer.group_send(self.room_group, {
                'type': 'hand_raise_event',
                'user_id': str(self.user.id),
                'name': self.user.get_full_name() or self.user.username,
                'raised': raised,
            })

        # Host acknowledges a hand raise
        elif t == 'acknowledge_hand':
            target_uid = data.get('target_user')
            await self.acknowledge_hand_raise(target_uid)
            await self.channel_layer.group_send(self.room_group, {
                'type': 'hand_acknowledged',
                'target_user': target_uid,
                'from_host': self.user.get_full_name(),
            })

        # Host controls
        elif t == 'host_control':
            if self.user.role in ('lecturer', 'admin') or self.user.is_staff:
                await self.channel_layer.group_send(self.room_group, {
                    'type': 'host_control_event',
                    'action': data.get('action'),
                    'target_user': data.get('target_user'),
                    'from_host': self.user.get_full_name(),
                })

        # Screen share
        elif t == 'screen_share':
            await self.channel_layer.group_send(self.room_group, {
                'type': 'screen_share_event',
                'user_id': str(self.user.id),
                'name': self.user.get_full_name(),
                'sharing': data.get('sharing', False),
            })

        # Question asked (pinned chat item)
        elif t == 'ask_question':
            question = data.get('message', '').strip()
            if question:
                await self.save_chat_message(question, pinned=True)
                await self.channel_layer.group_send(self.room_group, {
                    'type': 'question_asked',
                    'message': question,
                    'sender_id': str(self.user.id),
                    'sender_name': self.user.get_full_name() or self.user.username,
                    'timestamp': timezone.now().strftime('%H:%M'),
                })

    # ── Channel layer event handlers ──────────────────────────
    async def user_joined(self, event):
        await self.send(text_data=json.dumps(event))

    async def user_left(self, event):
        await self.send(text_data=json.dumps(event))

    async def webrtc_signal(self, event):
        await self.send(text_data=json.dumps(event))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    async def hand_raise_event(self, event):
        await self.send(text_data=json.dumps(event))

    async def hand_acknowledged(self, event):
        await self.send(text_data=json.dumps(event))

    async def host_control_event(self, event):
        await self.send(text_data=json.dumps(event))

    async def screen_share_event(self, event):
        await self.send(text_data=json.dumps(event))

    async def question_asked(self, event):
        await self.send(text_data=json.dumps(event))

    # ── DB helpers ────────────────────────────────────────────
    @database_sync_to_async
    def on_join(self):
        from apps.live_classes.models import LiveClass, ClassParticipant
        try:
            live_class = LiveClass.objects.get(room_id=self.room_id)
            role = 'host' if live_class.host_id == self.user.id else 'student'
            # update_or_create: reset left_at so re-joins are tracked
            ClassParticipant.objects.update_or_create(
                live_class=live_class,
                user=self.user,
                defaults={'role': role, 'left_at': None},
            )
            # If host joins → class goes live
            if role == 'host' and live_class.status == 'scheduled':
                live_class.status = 'live'
                live_class.started_at = timezone.now()
                live_class.save(update_fields=['status', 'started_at'])
        except LiveClass.DoesNotExist:
            pass

    @database_sync_to_async
    def on_leave(self):
        from apps.live_classes.models import LiveClass, ClassParticipant
        try:
            live_class = LiveClass.objects.get(room_id=self.room_id)
            ClassParticipant.objects.filter(
                live_class=live_class,
                user=self.user,
                left_at__isnull=True,
            ).update(left_at=timezone.now())
        except LiveClass.DoesNotExist:
            pass

    @database_sync_to_async
    def save_chat_message(self, message, pinned=False):
        from apps.live_classes.models import LiveClass, ClassChatMessage
        try:
            live_class = LiveClass.objects.get(room_id=self.room_id)
            ClassChatMessage.objects.create(
                live_class=live_class,
                sender=self.user,
                message=message,
                is_pinned=pinned,
            )
        except LiveClass.DoesNotExist:
            pass

    @database_sync_to_async
    def save_hand_raise(self, raised):
        from apps.live_classes.models import LiveClass, ClassHandRaise
        try:
            live_class = LiveClass.objects.get(room_id=self.room_id)
            if raised:
                ClassHandRaise.objects.get_or_create(
                    live_class=live_class,
                    student=self.user,
                    acknowledged=False,
                )
            else:
                ClassHandRaise.objects.filter(
                    live_class=live_class,
                    student=self.user,
                    acknowledged=False,
                ).delete()
        except LiveClass.DoesNotExist:
            pass

    @database_sync_to_async
    def acknowledge_hand_raise(self, target_user_id):
        from apps.live_classes.models import LiveClass, ClassHandRaise
        try:
            live_class = LiveClass.objects.get(room_id=self.room_id)
            ClassHandRaise.objects.filter(
                live_class=live_class,
                student_id=target_user_id,
                acknowledged=False,
            ).update(acknowledged=True, acknowledged_at=timezone.now())
        except LiveClass.DoesNotExist:
            pass
