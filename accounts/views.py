from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm
from django.conf import settings
from django.core.mail import send_mail
import requests
from django.http import JsonResponse, HttpResponse

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, "Invalid credentials")
    return render(request, 'login.html')

def user_register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # send welcome email
            subject = "Welcome to Holiday App"
            message = f"Hello {user.username},\n\nWelcome! Your registration was successful."
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = [user.email]
            try:
                send_mail(subject, message, from_email, recipient_list, fail_silently=False)
            except Exception as e:
                # log error in production; in dev console backend will print
                print("Email error:", e)
            messages.success(request, "Registration successful. Please login.")
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def home(request):
    username = request.user.username
    # fetch holidays from external API
    try:
        r = requests.get('https://date.nager.at/api/v3/publicholidays/2025/AT', timeout=10)
        r.raise_for_status()
        holidays = r.json()
    except Exception as e:
        holidays = []
        print("Error fetching holidays:", e)
    return render(request, 'home.html', {'username': username, 'holidays': holidays})

def user_logout(request):
    logout(request)
    return redirect('login')

# API endpoint that returns holidays JSON (project API)
def api_holidays(request):
    try:
        r = requests.get('https://date.nager.at/api/v3/publicholidays/2025/AT', timeout=10)
        r.raise_for_status()
        return JsonResponse(r.json(), safe=False)
    except Exception as e:
        return JsonResponse({'error': 'Unable to fetch holidays', 'details': str(e)}, status=500)

