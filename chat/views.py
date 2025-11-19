from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import ChatRoom, Message


@login_required
def chat_list(request):
    # Create a default room if no rooms exist
    if ChatRoom.objects.count() == 0:
        default_room = ChatRoom.objects.create(
            name="General",
            description="General discussion room"
        )
        default_room.members.add(request.user)

    rooms = ChatRoom.objects.all()
    return render(request, 'chat/chat_list.html', {'rooms': rooms})


@login_required
def room(request, room_name):
    # Get or create the room
    room, created = ChatRoom.objects.get_or_create(name=room_name)

    # Add current user to room members
    if request.user not in room.members.all():
        room.members.add(request.user)
        room.save()

    # If room was just created, set a default description
    if created and not room.description:
        room.description = f"Welcome to {room_name}!"
        room.save()

    # Get recent messages
    messages = Message.objects.filter(room=room).order_by('timestamp')[:50]

    return render(request, 'chat/room.html', {
        'room_name': room_name,
        'messages': messages,
        'room': room,
    })


from django.shortcuts import redirect
from django.contrib import messages


@login_required
def create_room(request):
    if request.method == 'POST':
        room_name = request.POST.get('roomName')
        room_description = request.POST.get('roomDescription', '')

        if room_name:
            room, created = ChatRoom.objects.get_or_create(name=room_name)
            if created:
                room.description = room_description
                room.members.add(request.user)
                room.save()
                messages.success(request, f'Room "{room_name}" created successfully!')
            else:
                messages.info(request, f'Room "{room_name}" already exists.')
            return redirect('room', room_name=room_name)
        else:
            messages.error(request, 'Room name is required.')
            return redirect('chat_list')

    return redirect('chat_list')