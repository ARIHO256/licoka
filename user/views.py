# from pyexpat.errors import messages
# from django.shortcuts import render, redirect
# from django.contrib.auth.forms import UserCreationForm
# # from .forms import createUserForm
# # from django.contrib.auth import authenticate, login
# # from .models import Profile, CATEGORY_USER
# from .forms import CreateUserProfileForm  # Update the import to use the new form
# from .forms import *
# from django.shortcuts import get_object_or_404
# from django.contrib.auth.models import User
# from django.contrib.auth.decorators import login_required
# from django.contrib.auth import update_session_auth_hash
# from django.contrib.auth import logout as auth_logout


# def user_login(request):
#     if request.method == 'POST':
#         form = CustomAuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             username = form.cleaned_data.get('username')
#             password = form.cleaned_data.get('password')
#             user = authenticate(request, username=username, password=password)
#             if user is not None:
#                 login(request, user)
#                 try:
#                     profile = user.profile
#                     category = profile.category
#                     if category == 'Admin':
#                         return redirect('admin_dashboard')
#                     else:
#                         return redirect('non_dashboard')
#                 except Profile.DoesNotExist:
#                     messages.error(request, 'User profile not found. Please contact an administrator.')
#                     return redirect('login')
#             else:
#                 form.add_error(None, 'Invalid username or password')
#     else:
#         form = CustomAuthenticationForm()
#     return render(request, 'user/login.html', {'form': form})


# def register(request):
#     if request.method == 'POST':
#         form = CreateUserProfileForm(request.POST, request.FILES)
#         if form.is_valid():
#             user = form.save()
#             full_names = form.cleaned_data.get('full_names')
#             category = form.cleaned_data.get('category')
#             address = form.cleaned_data.get('address')
#             whatsapp_no = form.cleaned_data.get('whatsapp_no')
#             image = form.cleaned_data.get('image')

#             # Create a profile instance for the new user
#             Profile.objects.create(
#                 staff=user,
#                 full_names=full_names,
#                 category=category,
#                 address=address,
#                 WhatsApp_No=whatsapp_no,
#                 image=image
#             )

#             # Authenticate and login the user
#             username = form.cleaned_data.get('username')
#             password = form.cleaned_data.get('password1')
#             user = authenticate(username=username, password=password)
#             if user is not None:
#                 login(request, user)
#                 return redirect('login')  
#             else:
#                 # Handle authentication failure
#                 return redirect('landing')  # Or any appropriate view

#     else:
#         form = CreateUserProfileForm()

#     context = {
#         'form': form, 
#     }
#     return render(request, 'user/register.html', context)

# #@login_required
# def users(request):
#     profiles = Profile.objects.all()
#     return render(request, 'user/users.html', {'profiles': profiles})


# def logout(request):
#     print("Entering custom_logout_view")
#     auth_logout(request)
#     print("User logged out")
#     return redirect('landing')

# # @login_required
# # def profile(request):
# #     return render(request, 'user/profile.html')

# @login_required
# def user_profile(request):
#     profile = Profile.objects.get(staff=request.user)
#     return render(request, 'user/profile.html', {'profile': profile})


# @login_required
# def user_delete(request, pk):
#     user = get_object_or_404(User, pk=pk)
#     profile = get_object_or_404(Profile, staff=user)
#     if request.method == 'POST':
#         user.delete()
#         return redirect('users')  # Replace 'users' with the name of your user list view
#     return render(request, 'product/user_delete.html', {'profile': profile})


# @login_required
# def user_update(request, pk):
#     user = get_object_or_404(User, pk=pk)
#     profile = get_object_or_404(Profile, staff=user)

#     if request.method == 'POST':
#         form = EditUserProfileForm(request.POST, request.FILES, instance=profile, user_instance=user)
#         if form.is_valid():
#             form.save()
#             update_session_auth_hash(request, user)  # Keep the user logged in after password change
#             return redirect('profile')  # Redirect to the profile page after successful update
#     else:
#         form = EditUserProfileForm(instance=profile, user_instance=user)

#     return render(request, 'user/user_update.html', {'form': form})

# @login_required
# def profile(request):
#     profile = Profile.objects.get(staff=request.user)
#     return render(request, 'user/profile.html', {'profile': profile})