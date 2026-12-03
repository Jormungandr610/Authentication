from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EntryForm, SignUpForm
from .models import Entry


def signup(request):
    if request.user.is_authenticated:
        return redirect('journal:entry_list')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.groups.add(Group.objects.get(name='Journal Members'))
            login(request, user)
            messages.success(request, 'Welcome to Daybook. Your private journal is ready.')
            return redirect('journal:entry_list')
    else:
        form = SignUpForm()

    return render(request, 'journal/signup.html', {'form': form})


@login_required
@permission_required('journal.view_entry', raise_exception=True)
def entry_list(request):
    entries = Entry.objects.filter(owner=request.user)
    return render(request, 'journal/entry_list.html', {'entries': entries})


@login_required
@permission_required('journal.add_entry', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def entry_create(request):
    form = EntryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        entry = form.save(commit=False)
        entry.owner = request.user
        entry.save()
        messages.success(request, 'Your entry has been saved.')
        return redirect(entry)
    return render(request, 'journal/entry_form.html', {'form': form})


@login_required
@permission_required('journal.view_entry', raise_exception=True)
def entry_detail(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    return render(request, 'journal/entry_detail.html', {'entry': entry})


@login_required
@permission_required('journal.change_entry', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def entry_update(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    form = EntryForm(request.POST or None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your changes have been saved.')
        return redirect(entry)
    return render(request, 'journal/entry_form.html', {'form': form, 'entry': entry})


@login_required
@permission_required('journal.delete_entry', raise_exception=True)
@require_http_methods(['GET', 'POST'])
def entry_delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, 'Your entry has been deleted.')
        return redirect('journal:entry_list')
    return render(request, 'journal/entry_confirm_delete.html', {'entry': entry})
