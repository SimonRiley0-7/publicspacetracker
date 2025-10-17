# analytics/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.http import HttpResponse, JsonResponse
from django.db.models import Avg, Count, IntegerField, Case, When
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth, ExtractHour
from django.urls import reverse_lazy
from .models import Report
from spaces.models import PublicSpace, UtilizationRecord
from django.utils import timezone
from datetime import timedelta
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from django.contrib import messages
from .forms import ReportForm

@login_required
def analytics_home(request):
    context = {
        'title': 'Analytics',
        'total_spaces': PublicSpace.objects.count(),
        'total_reports': Report.objects.count(),
    }
    return render(request, 'analytics/analytics_home.html', context)

class ReportListView(LoginRequiredMixin, ListView):
    model = Report
    template_name = 'analytics/report_list.html'
    context_object_name = 'report_list'
    paginate_by = 10

    def get_queryset(self):
        return Report.objects.all().order_by('-created_at')

class ReportDetailView(LoginRequiredMixin, DetailView):
    model = Report
    template_name = 'analytics/report_detail.html'
    context_object_name = 'report'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        report = self.get_object()
        utilization_records = UtilizationRecord.objects.none()
        for space in report.spaces.all():
            records = space.utilization_records.filter(
                timestamp__date__gte=report.date_from,
                timestamp__date__lte=report.date_to
            )
            utilization_records = utilization_records | records
        context['utilization_records'] = utilization_records
        context['average_utilization'] = utilization_records.aggregate(
            avg=Avg('utilization_percentage')
        )['avg'] or 0
        return context

class ReportUpdateView(LoginRequiredMixin, UpdateView):
    model = Report
    form_class = ReportForm
    template_name = 'analytics/report_form.html'
    success_url = reverse_lazy('report-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

class ReportCreateView(LoginRequiredMixin, CreateView):
    model = Report
    form_class = ReportForm
    template_name = 'analytics/report_form.html'
    success_url = reverse_lazy('report-list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        report = form.save()
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.setFont("Helvetica", 12)
        p.drawString(100, 750, f"Report: {report.title}")
        p.drawString(100, 730, f"Type: {report.get_report_type_display()}")
        p.drawString(100, 710, f"Period: {report.date_from} to {report.date_to}")
        
        y = 680
        for space in report.spaces.all():
            avg_utilization = UtilizationRecord.objects.filter(
                space=space,
                timestamp__date__gte=report.date_from,
                timestamp__date__lte=report.date_to
            ).aggregate(avg=Avg('utilization_percentage'))['avg'] or 0
            p.drawString(100, y, f"{space.name}: {avg_utilization:.1f}% utilization")
            y -= 20
            if y < 50:
                p.showPage()
                y = 750
        
        p.showPage()
        p.save()
        
        buffer.seek(0)
        report.file.save(f"{report.title}.pdf", buffer)
        report.save()
        
        messages.success(self.request, f'Report "{report.title}" created successfully!')
        return super().form_valid(form)

class ReportDeleteView(LoginRequiredMixin, DeleteView):
    model = Report
    template_name = 'analytics/report_confirm_delete.html'
    success_url = reverse_lazy('report-list')

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset  # Staff can delete any report
        return queryset.filter(created_by=self.request.user)

@login_required
def visualization(request):
    spaces = PublicSpace.objects.all()
    time_periods = ['daily', 'weekly', 'monthly']
    context = {
        'spaces': spaces,
        'time_periods': time_periods,
        'selected_space': request.GET.get('space', ''),
        'selected_period': request.GET.get('period', 'daily'),
    }
    return render(request, 'analytics/visualization.html', context)

@login_required
def get_chart_data(request):
    space_id = request.GET.get('space')
    period = request.GET.get('period', 'daily')
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)
    
    if space_id:
        records = UtilizationRecord.objects.filter(
            space_id=space_id,
            timestamp__gte=start_date
        )
    else:
        records = UtilizationRecord.objects.filter(timestamp__gte=start_date)
    
    if period == 'daily':
        records = records.annotate(date=TruncDate('timestamp'))
        grouping = 'date'
    elif period == 'weekly':
        records = records.annotate(date=TruncWeek('timestamp'))
        grouping = 'date'
    elif period == 'monthly':
        records = records.annotate(date=TruncMonth('timestamp'))
        grouping = 'date'
        
    data = records.values(grouping).annotate(
        avg_utilization=Avg('utilization_percentage'),
        total_count=Count('id')
    ).order_by(grouping)
    
    labels = []
    utilization_data = []
    
    for entry in data:
        if period == 'daily':
            labels.append(entry[grouping].strftime('%Y-%m-%d'))
        elif period == 'weekly':
            labels.append(f"Week of {entry[grouping].strftime('%Y-%m-%d')}")
        elif period == 'monthly':
            labels.append(entry[grouping].strftime('%b %Y'))
        utilization_data.append(float(entry['avg_utilization']) if entry['avg_utilization'] else 0)
    
    response_data = {
        'labels': labels,
        'datasets': [
            {
                'label': 'Average Utilization %',
                'data': utilization_data,
                'backgroundColor': 'rgba(52, 152, 219, 0.5)',
                'borderColor': 'rgba(52, 152, 219, 1)',
                'borderWidth': 1
            }
        ]
    }
    return JsonResponse(response_data)

@login_required
def get_distribution_data(request):
    space_id = request.GET.get('space')
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)

    queryset = UtilizationRecord.objects.filter(timestamp__gte=start_date)
    if space_id:
        queryset = queryset.filter(space_id=space_id)

    buckets = queryset.annotate(
        utilization_category=Case(
            When(utilization_percentage__lte=30, then=1),
            When(utilization_percentage__lte=60, then=2),
            When(utilization_percentage__lte=90, then=3),
            default=4,
            output_field=IntegerField()
        )
    ).values('utilization_category').annotate(count=Count('id')).order_by('utilization_category')

    labels = ['Low (0-30%)', 'Medium (30-60%)', 'High (60-90%)', 'Very High (90-100%)']
    data = [0, 0, 0, 0]
    for bucket in buckets:
        data[bucket['utilization_category'] - 1] = bucket['count']

    response_data = {
        'labels': labels,
        'datasets': [{
            'data': data,
            'backgroundColor': [
                'rgba(52, 152, 219, 0.7)',
                'rgba(46, 204, 113, 0.7)',
                'rgba(241, 196, 15, 0.7)',
                'rgba(231, 76, 60, 0.7)'
            ],
            'borderColor': [
                'rgba(52, 152, 219, 1)',
                'rgba(46, 204, 113, 1)',
                'rgba(241, 196, 15, 1)',
                'rgba(231, 76, 60, 1)'
            ],
            'borderWidth': 1
        }]
    }
    return JsonResponse(response_data)

@login_required
def get_weather_impact_data(request):
    space_id = request.GET.get('space')
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)

    queryset = UtilizationRecord.objects.filter(timestamp__gte=start_date)
    if space_id:
        queryset = queryset.filter(space_id=space_id)

    weather_data = queryset.exclude(weather_condition='').values('weather_condition').annotate(
        avg_utilization=Avg('utilization_percentage'),
        count=Count('id')
    ).order_by('weather_condition')

    labels = []
    data = []
    for entry in weather_data:
        if entry['count'] > 0:
            labels.append(entry['weather_condition'])
            data.append(float(entry['avg_utilization']) if entry['avg_utilization'] else 0)

    response_data = {
        'labels': labels,
        'datasets': [{
            'label': 'Average Utilization %',
            'data': data,
            'backgroundColor': 'rgba(241, 196, 15, 0.7)',
            'borderColor': 'rgba(241, 196, 15, 1)',
            'borderWidth': 1
        }]
    }
    return JsonResponse(response_data)

@login_required
def get_time_of_day_data(request):
    space_id = request.GET.get('space')
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)

    queryset = UtilizationRecord.objects.filter(timestamp__gte=start_date)
    if space_id:
        queryset = queryset.filter(space_id=space_id)

    weekday_data = queryset.filter(
        timestamp__week_day__in=[2, 3, 4, 5, 6]
    ).annotate(
        hour=ExtractHour('timestamp')
    ).values('hour').annotate(
        avg_utilization=Avg('utilization_percentage')
    ).order_by('hour')

    weekend_data = queryset.filter(
        timestamp__week_day__in=[1, 7]
    ).annotate(
        hour=ExtractHour('timestamp')
    ).values('hour').annotate(
        avg_utilization=Avg('utilization_percentage')
    ).order_by('hour')

    weekday_values = [0] * 24
    weekend_values = [0] * 24

    for entry in weekday_data:
        hour = entry['hour']
        weekday_values[hour] = float(entry['avg_utilization']) if entry['avg_utilization'] else 0

    for entry in weekend_data:
        hour = entry['hour']
        weekend_values[hour] = float(entry['avg_utilization']) if entry['avg_utilization'] else 0

    response_data = {
        'labels': [f'{h:02d}:00' for h in range(24)],
        'datasets': [
            {
                'label': 'Weekdays',
                'data': weekday_values,
                'backgroundColor': 'rgba(52, 152, 219, 0.5)',
                'borderColor': 'rgba(52, 152, 219, 1)',
                'borderWidth': 2,
                'tension': 0.4
            },
            {
                'label': 'Weekends',
                'data': weekend_values,
                'backgroundColor': 'rgba(46, 204, 113, 0.5)',
                'borderColor': 'rgba(46, 204, 113, 1)',
                'borderWidth': 2,
                'tension': 0.4
            }
        ]
    }
    return JsonResponse(response_data)