from django.db import models
from django.contrib.auth.models import User


class APIRequest(models.Model):
    """
    Log API requests for monitoring and analytics
    """
    timestamp = models.DateTimeField(auto_now_add=True)
    endpoint = models.CharField(max_length=200)
    method = models.CharField(max_length=10)
    request_data = models.JSONField(null=True, blank=True)
    response_status = models.IntegerField(null=True, blank=True)
    response_data = models.JSONField(null=True, blank=True)
    processing_time = models.FloatField(null=True, blank=True)
    user_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.method} {self.endpoint} - {self.timestamp}"
