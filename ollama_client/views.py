import requests
import json
import time
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import StreamingHttpResponse
from .models import APIRequest


class OllamaProxyView(APIView):
    """
    Middleware API that proxies requests to Ollama
    """
    
    def post(self, request, *args, **kwargs):
        """
        Proxy POST requests to Ollama API
        """
        start_time = time.time()
        endpoint = kwargs.get('endpoint', 'chat/completions')
        
        try:
            # Build Ollama URL
            ollama_url = f"{settings.OLLAMA_BASE_URL}/v1/{endpoint}"
            
            # Forward the request to Ollama
            response = requests.post(
                ollama_url,
                json=request.data,
                headers={'Content-Type': 'application/json'},
                timeout=settings.OLLAMA_TIMEOUT,
                stream=request.data.get('stream', False)
            )
            
            processing_time = time.time() - start_time
            
            # Log the request
            self._log_request(
                request, endpoint, response.status_code, 
                request.data, response.json() if response.content and not request.data.get('stream', False) else None,
                processing_time
            )
            
            # Handle streaming responses
            if request.data.get('stream', False):
                return StreamingHttpResponse(
                    response.iter_content(chunk_size=1024),
                    content_type=response.headers.get('content-type', 'application/json'),
                    status=response.status_code
                )
            
            # Return JSON response
            return Response(
                response.json() if response.content else {},
                status=response.status_code
            )
            
        except requests.exceptions.RequestException as e:
            processing_time = time.time() - start_time
            error_response = {'error': f'Ollama connection failed: {str(e)}'}
            
            self._log_request(
                request, endpoint, status.HTTP_502_BAD_GATEWAY,
                request.data, error_response, processing_time
            )
            
            return Response(error_response, status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            processing_time = time.time() - start_time
            error_response = {'error': f'Internal server error: {str(e)}'}
            
            self._log_request(
                request, endpoint, status.HTTP_500_INTERNAL_SERVER_ERROR,
                request.data, error_response, processing_time
            )
            
            return Response(error_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _log_request(self, request, endpoint, response_status, request_data, response_data, processing_time):
        """
        Log the API request
        """
        try:
            APIRequest.objects.create(
                endpoint=endpoint,
                method=request.method,
                request_data=request_data,
                response_status=response_status,
                response_data=response_data,
                processing_time=processing_time,
                user_ip=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        except Exception as e:
            # Don't let logging errors break the API
            print(f"Logging error: {e}")
    
    def _get_client_ip(self, request):
        """
        Get the client's IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')


class HealthCheckView(APIView):
    """
    Health check endpoint to verify Ollama is running and has models
    """
    
    def get(self, request):
        try:
            # Check if Ollama is responding
            response = requests.get(
                f"{settings.OLLAMA_BASE_URL}/api/tags",
                timeout=5  # Short timeout for health check
            )
            
            if response.status_code == 200:
                models_data = response.json()
                models = models_data.get('models', [])
                
                if len(models) > 0:
                    return Response({
                        'status': 'healthy',
                        'ollama_running': True,
                        'models_available': True,
                        'model_count': len(models),
                        'models': [model.get('name', 'Unknown') for model in models]
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({
                        'status': 'warning',
                        'ollama_running': True,
                        'models_available': False,
                        'model_count': 0,
                        'message': 'Ollama is running but no models are installed'
                    }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'status': 'unhealthy',
                    'ollama_running': False,
                    'models_available': False,
                    'message': f'Ollama responded with status {response.status_code}'
                }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
                
        except requests.exceptions.ConnectionError:
            return Response({
                'status': 'unhealthy',
                'ollama_running': False,
                'models_available': False,
                'message': 'Cannot connect to Ollama - service may be down'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except requests.exceptions.Timeout:
            return Response({
                'status': 'unhealthy',
                'ollama_running': False,
                'models_available': False,
                'message': 'Ollama connection timeout'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            return Response({
                'status': 'unhealthy',
                'ollama_running': False,
                'models_available': False,
                'message': f'Health check failed: {str(e)}'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class OllamaModelsView(APIView):
    """
    Get available models from Ollama
    """
    
    def get(self, request):
        try:
            response = requests.get(
                f"{settings.OLLAMA_BASE_URL}/api/tags",
                timeout=settings.OLLAMA_TIMEOUT
            )
            return Response(response.json(), status=response.status_code)
        except requests.exceptions.RequestException as e:
            return Response(
                {'error': f'Ollama connection failed: {str(e)}'},
                status=status.HTTP_502_BAD_GATEWAY
            )
