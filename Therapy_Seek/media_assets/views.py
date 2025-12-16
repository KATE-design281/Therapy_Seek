from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.urls import reverse

from .models import MediaAsset
from .forms import MediaAssetForm


@login_required
def dashboard_view(request):
    """Show all public media."""
    media_list = MediaAsset.objects.filter(is_public=True)
    query = request.GET.get('q')
    if query:
        media_list = media_list.filter(Q(title__icontains=query) | Q(description__icontains=query))
    
    paginator = Paginator(media_list, 10)
    page_number = request.GET.get('page')
    media_assets = paginator.get_page(page_number)
    
    return render(request, 'media_assets/dashboard.html', {
        'media_assets': media_assets,
        'query': query
    })


@login_required
def my_media_view(request):
    """Show all media uploaded by the logged-in user."""
    media_list = MediaAsset.objects.filter(uploaded_by=request.user)
    paginator = Paginator(media_list, 10)
    page_number = request.GET.get('page')
    media_assets = paginator.get_page(page_number)
    
    return render(request, 'media_assets/my_media.html', {
        'media_assets': media_assets
    })


@login_required
def upload_media_view(request):
    """Upload a new media asset."""
    if request.method == 'POST':
        form = MediaAssetForm(request.POST, request.FILES)
        if form.is_valid():
            media = form.save(commit=False)
            media.uploaded_by = request.user
            media.save()
            messages.success(request, 'Media asset uploaded successfully!')
            return redirect('media_assets:my_media')
    else:
        form = MediaAssetForm()
    
    return render(request, 'media_assets/upload_media.html', {'form': form})


@login_required
def media_detail_view(request, pk):
    """View a single media asset."""
    media = get_object_or_404(MediaAsset, pk=pk)

    # Only owner or superuser can see private media
    if not media.is_public and media.uploaded_by != request.user and not request.user.is_superuser:
        messages.error(request, 'This media is private.')
        return redirect('media_assets:dashboard')
    
    media.views_count += 1
    media.save(update_fields=['views_count'])

    return render(request, 'media_assets/media_detail.html', {
        'media': media,
        'can_edit': media.can_edit(request.user),
        'can_delete': media.can_delete(request.user)
    })


@login_required
def edit_media_view(request, pk):
    """Edit a media asset."""
    media = get_object_or_404(MediaAsset, pk=pk)
    if not media.can_edit(request.user):
        messages.error(request, 'You do not have permission to edit this media asset.')
        return redirect('media_assets:dashboard')

    if request.method == 'POST':
        form = MediaAssetForm(request.POST, request.FILES, instance=media)
        if form.is_valid():
            form.save()
            messages.success(request, 'Media asset updated successfully!')
            return redirect('media_assets:media_detail', pk=media.pk)
    else:
        form = MediaAssetForm(instance=media)

    return render(request, 'media_assets/edit_media.html', {'form': form, 'media': media})


@login_required
def delete_media_view(request, pk):
    """Delete a media asset."""
    media = get_object_or_404(MediaAsset, pk=pk)
    if not media.can_delete(request.user):
        messages.error(request, 'You do not have permission to delete this media asset.')
        return redirect('media_assets:dashboard')

    if request.method == 'POST':
        media.delete()
        messages.success(request, 'Media asset deleted successfully!')
        return redirect('media_assets:my_media')

    return render(request, 'media_assets/confirm_delete.html', {'media': media})


@login_required
def promote_media_view(request, pk):
    """Promote a media asset (e.g., payment workflow)."""
    media = get_object_or_404(MediaAsset, pk=pk)
    if request.user != media.uploaded_by and not request.user.is_superuser:
        messages.error(request, "You don't have permission to promote this media.")
        return redirect('media_assets:media_detail', pk=pk)

    return redirect(reverse('mediampesa:index') + f'?media_id={media.pk}')
