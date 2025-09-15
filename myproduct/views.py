from datetime import datetime, timedelta, timezone
from decimal import Decimal
from itertools import chain
import json
from operator import attrgetter
from pyexpat.errors import messages
from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib.auth.decorators import login_required
from .models import *
from .form import *
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.generic import View
from django.forms import inlineformset_factory, modelformset_factory
from django.db.models import Sum
from user.forms import *
from django.db.models import Sum, F
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
# from user.models import Profile
from django.contrib import messages
from django.db import IntegrityError, transaction
from itertools import chain
from django.db.models.functions import Coalesce
from django.db.models import Sum, Count, DecimalField
from collections import defaultdict
# from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.forms import formset_factory
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

def index(request):
 
    return render(request, 'site/index.html')

def landing(request):
    return render(request, 'site/landing.html')

def about(request):
    return render(request, 'site/about.html')

def site_academics(request):
    return render(request, 'site/academics.html')

def contacts(request):
    return render(request, 'site/contacts.html')

def life(request):
    return render(request, 'site/life.html')

def fees(request):
    return render(request, 'site/fees.html')


def site_services(request):
    return render(request, 'site/academics.html')

def news(request):
    return render(request, 'site/news.html')

