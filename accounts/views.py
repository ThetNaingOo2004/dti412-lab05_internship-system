from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required, permission_required
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from django.core.cache import cache
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .forms import CustomUserCreationForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = 300  # 5 minutes

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        cache_key = f"login_attempts_{username}"
        attempts = cache.get(cache_key, 0)

        if attempts >= MAX_LOGIN_ATTEMPTS:
            messages.error(request, "Too many failed attempts. Account temporarily locked for 5 minutes.")
            return render(request, 'accounts/login.html', {'form': AuthenticationForm()})

        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            cache.delete(cache_key)
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            cache.set(cache_key, attempts + 1, LOCKOUT_DURATION)
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out securely.")
    return redirect('login')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@never_cache
@login_required
def profile(request):
    roles = list(request.user.groups.values_list('name', flat=True))
    role_display = ", ".join(roles) if roles else ("Admin" if request.user.is_superuser else "Unassigned")
    return render(request, 'accounts/profile.html', {'role_display': role_display})

@never_cache
@login_required
@require_POST
def update_email_reauth(request):
    new_email = request.POST.get('new_email', '').strip()
    current_password = request.POST.get('current_password', '')

    if not request.user.check_password(current_password):
        messages.error(request, "Re-authentication failed. Incorrect password.")
        return redirect('profile')

    if new_email:
        request.user.email = new_email
        request.user.save()
        messages.success(request, "Email updated successfully after re-authentication.")
    return redirect('profile')

@never_cache
@login_required
def dashboard(request):
    user = request.user
    is_admin = user.is_superuser or user.groups.filter(name='Admin').exists()
    is_lecturer = user.groups.filter(name='Lecturer').exists()
    is_student = user.groups.filter(name='Student').exists()

    context = {
        'is_admin': is_admin,
        'is_lecturer': is_lecturer,
        'is_student': is_student,
    }

    if is_student:
        context['my_requests'] = InternshipRequest.objects.filter(student=user).order_by('-created_at')
    if is_lecturer or is_admin:
        context['review_queue'] = InternshipRequest.objects.all().order_by('-created_at')
    if is_admin:
        context['all_users'] = CustomUser.objects.all()

    return render(request, 'accounts/dashboard.html', context)

@never_cache
@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    return render(request, 'accounts/lecturer_dashboard.html')

@never_cache
@login_required
def create_request(request):
    if not (request.user.groups.filter(name='Student').exists() or request.user.is_superuser):
        raise PermissionDenied
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship_req = form.save(commit=False)
            internship_req.student = request.user
            internship_req.save()
            messages.success(request, "Internship request submitted!")
            return redirect('dashboard')
    else:
        form = InternshipRequestForm()
    return render(request, 'accounts/create_request.html', {'form': form})

@never_cache
@login_required
@require_POST
@permission_required('accounts.approve_internship_request', raise_exception=True)
def update_request_status(request, pk, status):
    if status not in ['Approved', 'Rejected']:
        return redirect('dashboard')

    internship_req = get_object_or_404(InternshipRequest, pk=pk)
    internship_req.status = status
    internship_req.save()
    messages.success(request, f"Request for {internship_req.company_name} marked as {status}.")
    return redirect('dashboard')