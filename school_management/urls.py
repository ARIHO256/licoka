from django.urls import path
from .views import login_view, dashboard_view, logout_view, UserCreateView, UserListView, UserDeleteView

app_name = 'school_management'
urlpatterns = [
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('logout/', logout_view, name='logout'),
    path('users/add/', UserCreateView.as_view(), name='user_add'),
    path('users/', UserListView.as_view(), name='user_list'),
    path('users/delete/<int:pk>/', UserDeleteView.as_view(), name='user_delete'),
]