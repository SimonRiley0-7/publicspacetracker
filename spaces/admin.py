# spaces/admin.py

from django.contrib import admin
from .models import SpaceCategory, PublicSpace, UtilizationRecord

@admin.register(SpaceCategory)
class SpaceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(PublicSpace)
class PublicSpaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'address', 'area_size', 'max_capacity', 'is_active')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'address')
    readonly_fields = ('created_at', 'updated_at')
    
@admin.register(UtilizationRecord)
class UtilizationRecordAdmin(admin.ModelAdmin):
    list_display = ('space', 'timestamp', 'occupancy_count', 'utilization_percentage', 'weather_condition')
    list_filter = ('space', 'timestamp', 'weather_condition')
    search_fields = ('space__name', 'notes')
    date_hierarchy = 'timestamp'