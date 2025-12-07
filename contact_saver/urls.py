from django.contrib import admin
from django.urls import path
from contactapp import views

urlpatterns = [
    path('', views.user_login, name="home"),       # default login
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('users/', views.users_list, name='users'),     # ← Missing tha (Ab add ho gaya)🔥

    path('chat/', views.chat_view, name='chat'),        # main chat list page
    path('chat/<int:uid>/', views.chat_id_view, name='chat_id'),

    path('call/<int:user_id>/', views.call_view, name='call'),
    path('video-call/<int:user_id>/', views.video_call_view, name='video_call'),

    path('admin/', admin.site.urls),
]
