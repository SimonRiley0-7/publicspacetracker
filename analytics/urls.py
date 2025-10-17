# analytics/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_home, name='analytics-home'),
    path('reports/', views.ReportListView.as_view(), name='report-list'),
    path('reports/<int:pk>/', views.ReportDetailView.as_view(), name='report-detail'),
    path('reports/new/', views.ReportCreateView.as_view(), name='report-create'),
    path('reports/<int:pk>/update/', views.ReportUpdateView.as_view(), name='report-update'),
    path('reports/<int:pk>/delete/', views.ReportDeleteView.as_view(), name='report-delete'),
    path('visualization/', views.visualization, name='visualization'),
    path('api/chart-data/', views.get_chart_data, name='chart-data'),
    path('api/distribution-data/', views.get_distribution_data, name='distribution-data'),
    path('api/weather-data/', views.get_weather_impact_data, name='weather-data'),
    path('api/time-of-day-data/', views.get_time_of_day_data, name='time-of-day-data'),
]