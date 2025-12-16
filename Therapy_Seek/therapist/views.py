from django.shortcuts import render, get_object_or_404, redirect
from accounts.decorators import therapist_required
from client.models import SessionRequest
from django.contrib import messages

# ---------------------------
# Therapist Dashboard
# ---------------------------
@therapist_required
def dashboard_view(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)

    # Query pending session requests
    pending_requests = SessionRequest.objects.filter(
        therapist=request.user,
        status="Pending"
    ).order_by('-created_at')  # latest first

    pending_requests_count = pending_requests.count()

    context = {
        'pending_requests': pending_requests,
        'pending_requests_count': pending_requests_count,
        'sidebar_hidden': sidebar_hidden
    }
    return render(request, 'therapist/dashboard.html', context)

# ---------------------------
# Therapist Clients
# ---------------------------
@therapist_required
def clients(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    accepted_sessions = SessionRequest.objects.filter(
        therapist=request.user, status="Accepted"
    )
    client_list = [session.client for session in accepted_sessions]
    return render(request, 'therapist/clients.html', {'clients': client_list, 'sidebar_hidden': sidebar_hidden})

# ---------------------------
# Session Requests
# ---------------------------
@therapist_required
def requests(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    session_requests = SessionRequest.objects.filter(
        therapist=request.user, status="Pending"
    )
    return render(request,'therapist/requests.html', {'session_requests': session_requests, 'sidebar_hidden': sidebar_hidden})

# ---------------------------
# Therapist Profile
# ---------------------------
@therapist_required
def profile(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    return render(request, 'therapist/profile.html', {'sidebar_hidden': sidebar_hidden})

# ---------------------------
# Accept / Reject Requests
# ---------------------------
@therapist_required
def accept_request(request, request_id):
    session_request = get_object_or_404(SessionRequest, id=request_id, therapist=request.user)
    session_request.status = "Accepted"
    session_request.save()
    messages.success(request, f"Session request from {session_request.client.username} has been accepted.")
    return redirect('therapist:requests')

@therapist_required
def reject_request(request, request_id):
    if request.method == "POST":
        session_request = get_object_or_404(SessionRequest, id=request_id, therapist=request.user)
        session_request.status = "Rejected"
        session_request.save()
    return redirect('therapist:requests')

# ---------------------------
# Toggle sidebar visibility
# ---------------------------
@therapist_required
def toggle_sidebar(request):
    sidebar_hidden = request.session.get('sidebar_hidden', False)
    request.session['sidebar_hidden'] = not sidebar_hidden
    return redirect(request.META.get('HTTP_REFERER', 'therapist:dashboard'))
