# spaces/models.py

from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User


class SpaceCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Space Categories"

class PublicSpace(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(SpaceCategory, on_delete=models.CASCADE, related_name='spaces')
    address = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    area_size = models.DecimalField(max_digits=10, decimal_places=2, help_text="Size in square meters")
    max_capacity = models.PositiveIntegerField(help_text="Maximum number of people")
    description = models.TextField(blank=True)
    amenities = models.JSONField(default=list, blank=True)  # Store as JSON list
    sustainability_features = models.JSONField(default=list, blank=True)  # Store as JSON list
    accessibility_features = models.JSONField(default=list, blank=True)  # Store as JSON list
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    image = models.ImageField(upload_to='spaces/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='spaces')
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('space-detail', kwargs={'pk': self.pk})
    
    def get_amenities_display(self):
        return ", ".join(self.amenities) if self.amenities else "None"
    
    def get_sustainability_features_display(self):
        return ", ".join(self.sustainability_features) if self.sustainability_features else "None"
    
    def get_accessibility_features_display(self):
        return ", ".join(self.accessibility_features) if self.accessibility_features else "None"

class UtilizationRecord(models.Model):
    space = models.ForeignKey(PublicSpace, on_delete=models.CASCADE, related_name='utilization_records')
    timestamp = models.DateTimeField()
    occupancy_count = models.PositiveIntegerField()
    utilization_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weather_condition = models.CharField(max_length=100, blank=True)
    temperature = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        if self.occupancy_count and self.space.max_capacity:
            self.utilization_percentage = (self.occupancy_count / self.space.max_capacity) * 100
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.space.name} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    class Meta:
        ordering = ['-timestamp']