from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from accounts.decorators import client_required
from .models import SessionRequest
from accounts.models import User

@client_required
def dashboard(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    return render(request, 'client/dashboard.html', {'sidebar_hidden': sidebar_hidden})

@client_required
def find_therapist(request):
    therapists = User.objects.filter(user_type='therapist')
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    return render(request, 'client/find_therapist.html', {'therapists': therapists, 'sidebar_hidden': sidebar_hidden})
    
@client_required
def request_session(request, therapist_id):
    if request.method == "POST":
        therapist = get_object_or_404(User, pk=therapist_id, user_type='therapist')
        SessionRequest.objects.create(
            client=request.user,
            therapist=therapist,
            status="Pending"
        )
        messages.success(request, f"Session request sent to {therapist.username}")
    return redirect('client:my_sessions')

@client_required
def my_sessions(request):
    session_requests = SessionRequest.objects.filter(client=request.user)
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    return render(request, 'client/my_sessions.html', {'session_requests': session_requests, 'sidebar_hidden': sidebar_hidden})

@client_required
def profile(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    return render(request, 'client/profile.html', {'sidebar_hidden': sidebar_hidden})

# ---------------------------
# Cancel a pending session request
# ---------------------------
@client_required
def cancel_request(request, request_id):
    session_request = get_object_or_404(SessionRequest, id=request_id, client=request.user)
    if session_request.status == "Pending":
        session_request.status = "Cancelled"
        session_request.save()
        messages.success(request, "Your session request has been cancelled.")
    else:
        messages.warning(request, "Only pending requests can be cancelled.")
    return redirect('client:my_sessions')

# ---------------------------
# Toggle sidebar visibility
# ---------------------------
@client_required
def toggle_sidebar(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    request.session['sidebar_hidden'] = not sidebar_hidden
    return redirect(request.META.get('HTTP_REFERER', 'client:dashboard'))
