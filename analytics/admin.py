# analytics/admin.py

from django.contrib import admin
from .models import Report, SustainabilityMetric

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'date_from', 'date_to', 'created_at')
    list_filter = ('report_type', 'date_from', 'date_to')
    search_fields = ('title',)
    filter_horizontal = ('spaces',)

@admin.register(SustainabilityMetric)
class SustainabilityMetricAdmin(admin.ModelAdmin):
    list_display = ('space', 'date', 'energy_saved', 'water_saved', 'carbon_footprint_reduced', 'waste_reduced')
    list_filter = ('space', 'date')
    search_fields = ('space__name',)
    date_hierarchy = 'date'