from myproduct.models import *
from user.models import Profile
from django.db.models import Sum, F


# def user_profile(request):
#     if request.user.is_authenticated:
#         try:
#             profile = Profile.objects.get(staff=request.user)
#             # Include category-specific content in the context
#             category_content = get_category_content(profile.category)
#             return {'user_profile': profile, 'category_content': category_content}
#         except Profile.DoesNotExist:
#             return {'user_profile': None, 'category_content': None}
#     return {'user_profile': None, 'category_content': None}


def user_profile(request):
    if request.user.is_authenticated:
        try:
            profile = Profile.objects.get(staff=request.user)
            category = profile.category
            # Include category-specific content in the context
            category_content = get_category_content(category)
            return {'user_profile': profile, 'category_content': category_content, 'category': category}
        except Profile.DoesNotExist:
            return {'user_profile': None, 'category_content': None, 'category': None}
    return {'user_profile': None, 'category_content': None, 'category': None}


def get_category_content(category):

    if category == 'Headteacher':
        return {
            'links': [
                {'name': 'Home', 'url': '/accounts_dashboard/', 'icon_class': 'fas fa-home'},
                {'name': 'Profile', 'url': '/profile/', 'icon_class': 'fas fa-user'},
                {'name': 'Manage Users', 'url': '/users/', 'icon_class': 'fas fa-users'},
                {'name': 'Add User', 'url': '/register/', 'icon_class': 'fas fa-user-plus'},
                {'name': 'Exit', 'url': '/logout/', 'icon_class': 'fas fa-sign-out-alt'},
            ],

        }

 


    else:
        return {

            'content': [
                {'head': 'You are most welcome to this panel', 'paragraph': 'Content for User Section 1...'},
                {'Costs': 'User Section 2', 'paragraph': 'Content for User Section 2...'},
                {'Sales': 'User Section 3', 'paragraph': 'Content for User Section 3...'},
            ],




        }