from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied

def therapist_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.user_type == 'therapist':
            return view_func(request, *args, **kwargs)
        raise PermissionDenied
    return wrapper

def client_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.user_type == 'client':
            return view_func(request, *args, **kwargs)
        raise PermissionDenied
    return view_func

