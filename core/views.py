# core/views.py

from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone  # Correct
from spaces.models import PublicSpace, UtilizationRecord
from analytics.models import SustainabilityMetric
from django.db.models import Avg, Count, Sum
from datetime import datetime, timedelta
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth, ExtractHour

def home(request):
    spaces_count = PublicSpace.objects.count()
    active_spaces = PublicSpace.objects.filter(is_active=True).count()
    context = {
        'title': 'Home',
        'spaces_count': spaces_count,
        'active_spaces': active_spaces
    }
    return render(request, 'core/home.html', context)

@login_required
def dashboard(request):
    # Get recent spaces
    recent_spaces = PublicSpace.objects.order_by('-created_at')[:5]
    
    # Get recent utilization records
    recent_records = UtilizationRecord.objects.order_by('-timestamp')[:10]
    
    # Calculate average utilization
    last_30_days = datetime.now() - timedelta(days=30)
    avg_utilization = UtilizationRecord.objects.filter(
        timestamp__gte=last_30_days
    ).aggregate(avg=Avg('utilization_percentage'))
    
    # Get sustainability metrics
    sustainability = SustainabilityMetric.objects.filter(
        date__gte=last_30_days
    ).aggregate(
        energy_saved=Sum('energy_saved'),
        water_saved=Sum('water_saved'),
        carbon_reduced=Sum('carbon_footprint_reduced')
    )
    
    context = {
        'title': 'Dashboard',
        'recent_spaces': recent_spaces,
        'recent_records': recent_records,
        'avg_utilization': avg_utilization['avg'] or 0,
        'sustainability': sustainability
    }
    
    return render(request, 'core/dashboard.html', context)

@login_required
def get_dashboard_chart_data(request):
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)

    records = UtilizationRecord.objects.filter(
        timestamp__gte=start_date
    ).annotate(
        week=TruncWeek('timestamp')
    ).values('week').annotate(
        avg_utilization=Avg('utilization_percentage')
    ).order_by('week')

    labels = []
    data = []
    for entry in records:
        labels.append(f"Week of {entry['week'].strftime('%Y-%m-%d')}")
        data.append(float(entry['avg_utilization']) if entry['avg_utilization'] else 0)

    response_data = {
        'labels': labels,
        'datasets': [{
            'label': 'Average Utilization %',
            'data': data,
            'backgroundColor': 'rgba(52, 152, 219, 0.5)',
            'borderColor': 'rgba(52, 152, 219, 1)',
            'borderWidth': 2,
            'tension': 0.4
        }]
    }

    return JsonResponse(response_data)