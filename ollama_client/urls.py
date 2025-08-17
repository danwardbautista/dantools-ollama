from django.urls import path, re_path
from . import views

urlpatterns = [
    # Health check endpoint
    path('health/', views.HealthCheckView.as_view(), name='health_check'),
    
    # OpenAI-compatible endpoints
    re_path(r'^v1/(?P<endpoint>.+)$', views.OllamaProxyView.as_view(), name='ollama_proxy'),
    
    # Models endpoint
    path('models/', views.OllamaModelsView.as_view(), name='ollama_models'),
    
    # Default chat completions endpoint
    path('v1/chat/completions', views.OllamaProxyView.as_view(), name='chat_completions'),
]