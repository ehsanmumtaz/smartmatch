from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q, Max
from django.shortcuts import get_object_or_404
from .models import Conversation, Message
from users.models import CustomUser
from jobs.models import JobListing


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_conversations(request):
    user = request.user
    if user.role == 'job_seeker':
        convs = Conversation.objects.filter(seeker=user).select_related('employer', 'job')
    else:
        convs = Conversation.objects.filter(employer=user).select_related('seeker', 'job')

    # Annotate with last message time to avoid JOIN duplication from order_by on related field
    convs = convs.annotate(
        last_msg_time=Max('messages__created_at')
    ).order_by('-last_msg_time')

    data = []
    for c in convs:
        last_msg = c.messages.last()
        other = c.employer if user.role == 'job_seeker' else c.seeker
        data.append({
            'id':           c.id,
            'other_user':   {'id': other.id, 'name': f"{other.first_name} {other.last_name}"},
            'job_title':    c.job.title if c.job else None,
            'job_id':       c.job.id if c.job else None,
            'last_message': last_msg.content if last_msg else '',
            'last_time':    last_msg.created_at.isoformat() if last_msg else None,
            'unread_count': c.unread_count(user),
        })
    return Response(data)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def conversation_messages(request, conv_id):
    user = request.user
    conv = get_object_or_404(
        Conversation,
        Q(seeker=user) | Q(employer=user),
        id=conv_id,
    )

    if request.method == 'GET':
        # Mark all as read
        conv.messages.filter(is_read=False).exclude(sender=user).update(is_read=True)
        msgs = conv.messages.select_related('sender').all()
        return Response([{
            'id':          m.id,
            'sender_id':   m.sender.id,
            'sender_name': f"{m.sender.first_name} {m.sender.last_name}",
            'content':     m.content,
            'is_read':     m.is_read,
            'created_at':  m.created_at.isoformat(),
            'is_mine':     m.sender == user,
        } for m in msgs])

    # POST — send a message
    content = request.data.get('content', '').strip()
    if not content:
        return Response({'error': 'Message cannot be empty.'}, status=400)

    msg = Message.objects.create(conversation=conv, sender=user, content=content)

    # Notify the other party
    other = conv.employer if user.role == 'job_seeker' else conv.seeker
    try:
        from dashboard.utils import create_notification
        create_notification(
            user=other,
            notification_type='message',
            title=f"New message from {user.first_name}",
            message=content[:80],
            action_url=f"/messages/{conv.id}",
        )
    except Exception:
        pass

    return Response({
        'id':         msg.id,
        'content':    msg.content,
        'created_at': msg.created_at.isoformat(),
        'is_mine':    True,
    }, status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_conversation(request):
    """
    Employer or seeker starts a conversation.
    Body: { other_user_id, job_id (optional) }
    Returns the existing conversation if one already exists for this
    (seeker, employer, job) combination — no duplicates created.
    """
    user     = request.user
    other_id = request.data.get('other_user_id')
    job_id   = request.data.get('job_id')

    other = get_object_or_404(CustomUser, id=other_id)
    job   = JobListing.objects.filter(id=job_id).first() if job_id else None

    if user.role == 'job_seeker':
        seeker, employer = user, other
    else:
        seeker, employer = other, user

    conv, created = Conversation.objects.get_or_create(
        seeker=seeker,
        employer=employer,
        job=job,
    )
    return Response({'conversation_id': conv.id, 'created': created})