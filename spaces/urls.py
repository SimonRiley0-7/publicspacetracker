# spaces/urls.py (update)

from django.urls import path
from . import views

# spaces/urls.py (update)

urlpatterns = [
    path('', views.SpaceListView.as_view(), name='space-list'),
    path('<int:pk>/', views.SpaceDetailView.as_view(), name='space-detail'),
    path('new/', views.SpaceCreateView.as_view(), name='space-create'),
    path('<int:pk>/update/', views.SpaceUpdateView.as_view(), name='space-update'),
    path('<int:pk>/delete/', views.SpaceDeleteView.as_view(), name='space-delete'),
    path('add-category/', views.add_category, name='add-category'),
    path('<int:space_id>/add-record/', views.add_utilization_record, name='add-utilization-record'),
    path('<int:space_id>/chart-data/', views.get_space_chart_data, name='space-chart-data'),
]