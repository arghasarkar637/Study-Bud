from django.shortcuts import render, redirect
from django.db.models import Q
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Room, Topic, Message, User
from .forms import RoomForm, UserForm, MyUserCreationFrom

# rooms = [
#     {'id' : 1, 'name' : 'Learn python'},
#     {'id' : 2, 'name' : 'Design with me'},
#     {'id' : 3, 'name' : 'Frontend Developers'},
# ]
def loginPage(req):
    page = 'login'
    if req.user.is_authenticated:
        return redirect('home')

    if req.method == 'POST':
        email = req.POST.get('email').lower()
        password = req.POST.get('password')

        try:
            user = User.objects.get(email = email)
        except:
            messages.error(req, "User does not exist❌.")

        user = authenticate(req, email=email, password=password)
        if user is not None:
            login(req, user)
            return redirect('home')
        else:
            messages.error(req, "Username Or Password dose not exist❌.")

    context = {'page' : page}
    return render(req, 'base/login_register.html', context)

@login_required
def logoutUser(req):
    logout(req)
    return redirect('home')

def registerPage(req):
    form = MyUserCreationFrom()

    if req.method == 'POST':
        form = MyUserCreationFrom(req.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()
            login(req, user)
            return redirect('home')
        else:
            messages.error(req, 'An error occured during registration')

    return render(req, 'base/login_register.html', {'form' : form})

def home(req):
    q = req.GET.get('q') if req.GET.get('q') != None else ''
    rooms = Room.objects.filter(
        Q(topic__name__icontains=q) |
        Q(name__icontains = q) |
        Q(description__icontains = q) 
    )
    topics = Topic.objects.all()
    room_count = rooms.count()
    room_messages = Message.objects.filter(
    Q(room__topic__name__icontains=q) |
    Q(body__icontains=q) |
    Q(user__username__icontains=q)).order_by('-created')

    context = {
        'rooms': rooms,
        'topics': topics,
        'room_count' : room_count,
        'room_messages' : room_messages,
    }
    return render(req, 'base/home.html', context)


def room(req, pk):
    room = Room.objects.get(id=pk)
    room_messages = room.message_set.all().order_by('-created')
    participants = room.participants.all()

    if req.method == 'POST':
        message = Message.objects.create(
            user=req.user,
            room=room,
            body=req.POST.get('body')
        )
        room.participants.add(req.user)
        return redirect('room', pk=room.id)
    
    context = {'room' : room, 'room_messages' : room_messages, 'participants': participants}
    return render(req, 'base/room.html', context)

def userProfile(req, pk):
    user = User.objects.get(id=pk)
    rooms = user.room_set.all()
    room_messages = user.message_set.all()
    topics = Topic.objects.all()
    context = {'user': user, 'rooms' : rooms, 'room_messages': room_messages, 'topics': topics}
    return render(req, 'base/profile.html', context)

@login_required(login_url='login')
def createRoom(req):
    form = RoomForm()
    topics = Topic.objects.all()
    if req.method == 'POST':
        topic_name = req.POST.get('topic')
        topic, created = Topic.objects.get_or_create(name=topic_name)
        Room.objects.create(
            host=req.user,
            topic=topic,
            name=req.POST.get('name'),
            description=req.POST.get('description'),
        )
        return redirect('home') 
        
    context = {'form' : form, 'topics': topics}
    return render(req, 'base/room_form.html', context)

@login_required(login_url='login')
def updateRoom(req, pk):
    room = Room.objects.get(id=pk)
    form = RoomForm(instance= room)
    topics = Topic.objects.all()

    if req.user != room.host:
        return HttpResponse('You are not allowed here!!🚫')

    if req.method == 'POST':
        topic_name = req.POST.get('topic')
        topic, created = Topic.objects.get_or_create(name=topic_name)
        room.name = req.POST.get('name')
        room.topic = Topic
        room.description = req.POST.get('description')
        room.save()

        return redirect('home')

    context = {"form" : form, 'topics': topics, 'room':room}
    return render(req, 'base/room_form.html', context)

@login_required(login_url='login')
def deleteRoom(req, pk):
    room = Room.objects.get(id=pk)

    if req.user != room.host:
       return HttpResponse('You are not allowed here!!🚫')

    if req.method == 'POST':
        room.delete()
        return redirect('home')

    return render(req, 'base/delete.html', {'obj': room})

@login_required(login_url='login')
def deleteMessage(req, pk):
    messages = Message.objects.get(id=pk)

    if req.user != messages.user:
       return HttpResponse('You are not allowed here!!🚫')

    if req.method == 'POST':
        messages.delete()
        return redirect('home')

    return render(req, 'base/delete.html', {'obj': messages})

@login_required(login_url='login')
def updateUser(request):
    user = request.user
    form = UserForm(instance=request.user)

    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect('user-profile', pk=user.id)
    context ={'form': form}
    return render(request, 'base/update-user.html', context)

