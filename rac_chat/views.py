from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import ChatMessageCreateForm
from django.http import Http404
from .models import *
# Create your views here.

@login_required
def chat_view(response, chatroom_name="public-chat"):
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    chat_messages = chat_group.chat_messages.all()[:30]
    form = ChatMessageCreateForm()

    #private chatroom
    other_user = None
    if chat_group.is_private:
        if response.user not in chat_group.members.all():
            raise Http404()
        for member in chat_group.members.all():
            if member != response.user:
                other_user = member
                break
    
    if response.htmx:
        form = ChatMessageCreateForm(response.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.author = response.user
            message.group = chat_group
            message.save()
            context = {
                "message": message,
                "user" : response.user
            }
            return render(response, "rac_chat/partials/chat_message_p.html", context)

    context = {
        "chat_messages": chat_messages,
        "form": form,
        "other_user": other_user,
        "chatroom_name": chatroom_name
    }

    return render(response, "rac_chat/chat.html", context)


@login_required
def get_or_create_chatroom(request, username):
    # If the user is trying to chat with themselves, redirect based on their role
    if request.user.username == username:
        return redirect("customer-home" if request.user.is_customer else "chef-home")
    
    # Get the user to chat with
    try:
        other_user = User.objects.get(username=username)
    except User.DoesNotExist:
        # Handle the case where the user does not exist
        return redirect("customer-home" if request.user.is_customer else "chef-home")

    # Get all private chatrooms of the current user
    my_private_chatrooms = request.user.chat_groups.filter(is_private=True)
    
    # Look for an existing chatroom with the specified user
    for chatroom in my_private_chatrooms:
        if other_user in chatroom.members.all():
            return redirect('chatroom', chatroom.group_name)
    
    # If no chatroom exists, create a new private chatroom
    chatroom = ChatGroup.objects.create(is_private=True)
    chatroom.members.add(other_user, request.user)
    
    # Redirect to the newly created chatroom
    return redirect('chatroom', chatroom.group_name)
