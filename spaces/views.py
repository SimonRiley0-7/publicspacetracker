# spaces/views.py

from datetime import timedelta
from django.utils import timezone  # Correct
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Q
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
)
from .models import PublicSpace, SpaceCategory, UtilizationRecord
from .forms import PublicSpaceForm, SpaceCategoryForm, UtilizationRecordForm
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth, ExtractHour

class SpaceListView(LoginRequiredMixin, ListView):
    model = PublicSpace
    template_name = 'spaces/space_list.html'
    context_object_name = 'spaces'
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        category = self.request.GET.get('category')
        min_utilization = self.request.GET.get('min_utilization')
        has_accessibility = self.request.GET.get('accessibility')

        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(address__icontains=query) |
                Q(description__icontains=query)
            )
        
        if category:
            queryset = queryset.filter(category__id=category)
        
        if min_utilization:
            space_ids = UtilizationRecord.objects.filter(
                utilization_percentage__gte=min_utilization
            ).values('space_id').distinct()
            queryset = queryset.filter(id__in=space_ids)
        
        if has_accessibility:
            queryset = queryset.exclude(accessibility_features=[])

        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = SpaceCategory.objects.all()
        context['q'] = self.request.GET.get('q', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['min_utilization'] = self.request.GET.get('min_utilization', '')
        context['has_accessibility'] = self.request.GET.get('accessibility', '')
        return context


class SpaceDetailView(LoginRequiredMixin, DetailView):
    model = PublicSpace
    template_name = 'spaces/space_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        space = self.get_object()
        
        # Get utilization records for this space
        context['records'] = UtilizationRecord.objects.filter(space=space).order_by('-timestamp')[:10]
        
        # Calculate average utilization - simpler approach using aggregate
        avg_result = UtilizationRecord.objects.filter(space=space).aggregate(avg=Avg('utilization_percentage'))
        context['avg_utilization'] = avg_result['avg']
        
        # Add utilization form
        context['form'] = UtilizationRecordForm()
        
        return context


class SpaceCreateView(LoginRequiredMixin, CreateView):
    model = PublicSpace
    form_class = PublicSpaceForm
    template_name = 'spaces/space_form.html'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, f'Public space "{form.instance.name}" has been created!')
        return super().form_valid(form)

# spaces/views.py (update SpaceUpdateView and SpaceDeleteView)

class SpaceUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = PublicSpace
    form_class = PublicSpaceForm
    template_name = 'spaces/space_form.html'

    def form_valid(self, form):
        messages.success(self.request, f'Public space "{form.instance.name}" has been updated!')
        return super().form_valid(form)
    
    def test_func(self):
        space = self.get_object()
        user_profile = getattr(self.request.user, 'userprofile', None)
        return user_profile and user_profile.role in ['admin', 'manager'] or self.request.user == space.created_by

class SpaceDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = PublicSpace
    template_name = 'spaces/space_confirm_delete.html'
    success_url = '/spaces/'
    
    def test_func(self):
        space = self.get_object()
        user_profile = getattr(self.request.user, 'userprofile', None)
        return user_profile and user_profile.role in ['admin', 'manager'] or self.request.user == space.created_by
    
    def delete(self, request, *args, **kwargs):
        space = self.get_object()
        messages.success(request, f'Public space "{space.name}" has been deleted!')
        return super().delete(request, *args, **kwargs)
    model = PublicSpace
    template_name = 'spaces/space_confirm_delete.html'
    success_url = '/spaces/'
    
    def test_func(self):
        space = self.get_object()
        # Allow the creator or staff members to delete
        return self.request.user == space.created_by or self.request.user.is_staff
    
    def delete(self, request, *args, **kwargs):
        space = self.get_object()
        messages.success(request, f'Public space "{space.name}" has been deleted!')
        return super().delete(request, *args, **kwargs)


@login_required
def add_utilization_record(request, space_id):
    space = get_object_or_404(PublicSpace, id=space_id)
    
    if request.method == 'POST':
        form = UtilizationRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.space = space
            record.recorded_by = request.user
            record.save()
            messages.success(request, 'Utilization record added successfully!')
            return redirect('space-detail', pk=space_id)
    
    return redirect('space-detail', pk=space_id)

@login_required
def add_category(request):
    if request.method == 'POST':
        form = SpaceCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully!')
            return redirect('space-create')
    else:
        form = SpaceCategoryForm()
    
    return render(request, 'spaces/category_form.html', {'form': form})

@login_required
def get_space_chart_data(request, space_id):
    space = get_object_or_404(PublicSpace, id=space_id)
    days = int(request.GET.get('days', 7))
    start_date = timezone.now() - timedelta(days=days)

    records = UtilizationRecord.objects.filter(
        space=space,
        timestamp__gte=start_date
    ).annotate(
        day=TruncDate('timestamp')
    ).values('day').annotate(
        avg_utilization=Avg('utilization_percentage')
    ).order_by('day')

    labels = []
    data = []
    for entry in records:
        labels.append(entry['day'].strftime('%Y-%m-%d'))
        data.append(float(entry['avg_utilization']) if entry['avg_utilization'] else 0)

    response_data = {
        'labels': labels,
        'datasets': [{
            'label': 'Utilization %',
            'data': data,
            'backgroundColor': 'rgba(46, 204, 113, 0.6)',
            'borderColor': 'rgba(46, 204, 113, 1)',
            'borderWidth': 1
        }]
    }

    return JsonResponse(response_data)