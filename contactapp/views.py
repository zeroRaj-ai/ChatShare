from django.shortcuts import render, redirect, get_object_or_404
from .models import Contact, PrivateMessage
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib.auth.models import User
from .models import PrivateMessage



# =========== HOME (Contact Form) ===========
def home(request):
    if request.method == "POST":
        Contact.objects.create(
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            phone=request.POST.get("phone"),
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )
        messages.success(request, "Message Submitted Successfully!")
        return redirect("/")
    return render(request, "home.html")


# =========== Admin Messages ===========
@login_required
def show_messages(request):
    data = Contact.objects.all().order_by("-date")
    return render(request, "messages.html", {"data": data})


# =========== SIGNUP ===========
def signup_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            messages.error(request, "Password & Confirm Same Hone Chahiye!")
            return redirect("/signup/")

        if User.objects.filter(username=phone).exists():
            messages.error(request, "Ye Number Pehle Se Registered Hai!")
            return redirect("/signup/")

        User.objects.create_user(username=phone, first_name=name, password=password)
        messages.success(request, "Account Created! Ab Login Karo.")
        return redirect("/login/")

    return render(request, "signup.html")


# =========== LOGIN ===========
def user_login(request):
    if request.method == "POST":
        phone = request.POST.get("phone")
        password = request.POST.get("password")

        user = authenticate(username=phone, password=password)

        if user:
            login(request, user)
            return redirect("/users/")

        messages.error(request, "Galat Phone Ya Password")
        return redirect("/login/")

    return render(request, "login.html")


# =========== LOGOUT ===========
def user_logout(request):
    logout(request)
    return redirect("/login/")


# =========== USERS LIST PAGE ===========
@login_required
def users_list(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, "users.html", {"users": users})


# =========== MAIN CHAT PAGE ===========
@login_required
def chat_view(request):
    users = User.objects.exclude(id=request.user.id)
    active_user_id = request.GET.get("user")
    active_user = None
    messages_qs = []

    if active_user_id:
        active_user = get_object_or_404(User, id=active_user_id)
        messages_qs = PrivateMessage.objects.filter(
            sender__in=[request.user, active_user],
            receiver__in=[request.user, active_user]
        ).order_by("timestamp")

    if request.method == "POST" and active_user:
        msg = request.POST.get("message")
        if msg.strip():
            PrivateMessage.objects.create(sender=request.user, receiver=active_user, text=msg)

        return redirect(f"/chat/?user={active_user.id}")

    return render(request, "chat.html", {"users": users, "active_user": active_user, "messages": messages_qs})


# =========== SUPPORT /chat/1/ URL ===========
@login_required
def chat_id_view(request, uid):
    return redirect(f"/chat/?user={uid}")


# =========== AUDIO CALL ===========
@login_required
def call_view(request, user_id):
    other = get_object_or_404(User, id=user_id)
    room_name = f"audio_{min(request.user.id, other.id)}_{max(request.user.id, other.id)}"
    return render(request, "call.html", {"other": other, "room_name": room_name, "only_audio": True})


# =========== VIDEO CALL ===========
@login_required
def video_call_view(request, user_id):
    other = get_object_or_404(User, id=user_id)
    room_name = f"video_{min(request.user.id, other.id)}_{max(request.user.id, other.id)}"
    return render(request, "call.html", {"other": other, "room_name": room_name, "only_audio": False})

@login_required
def chat_messages(request, uid):
    other = User.objects.get(id=uid)

    msgs = PrivateMessage.objects.filter(
        sender__in=[request.user, other],
        receiver__in=[request.user, other]
    ).order_by("timestamp")

    data = []
    for m in msgs:
        data.append({
            "id": m.id,
            "text": m.text,
            "sender": "me" if m.sender == request.user else "other",
            "time": m.timestamp.strftime("%H:%M"),
        })

    return JsonResponse({"messages": data})
