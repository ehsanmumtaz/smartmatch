from django.urls import path
from . import views

urlpatterns = [
    path('',              views.list_conversations,    name='conversations'),
    path('start/',        views.start_conversation,    name='start-conversation'),
    path('<int:conv_id>/',views.conversation_messages, name='conversation-messages'),
]