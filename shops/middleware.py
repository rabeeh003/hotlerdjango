from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.contrib.auth import get_user_model
from shops.models import Shop
import json

User = get_user_model()


class ShopPlanValidationMiddleware(MiddlewareMixin):
    """Middleware to validate shop subscription plans and update shop status"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        # Paths that don't require shop plan validation
        self.exempt_paths = [
            '/admin/',
            '/api/auth/login/',
            '/api/auth/refresh/',
            '/api/subscriptions/plans/',
        ]
        super().__init__(get_response)
    
    def __call__(self, request):
        # Skip validation for exempt paths
        if any(request.path.startswith(path) for path in self.exempt_paths):
            return self.get_response(request)
        
        # Skip validation for non-API requests
        if not request.path.startswith('/api/'):
            return self.get_response(request)
        
        # Skip validation for OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return self.get_response(request)
        
        # Try to authenticate the user
        jwt_auth = JWTAuthentication()
        try:
            auth_result = jwt_auth.authenticate(request)
            if auth_result is None:
                # No token provided, let DRF handle it
                return self.get_response(request)
            
            user, token = auth_result
            request.user = user
            
            # Validate shop and subscription for authenticated users
            if hasattr(user, 'shop') and user.shop:
                shop = user.shop
                
                # Check if shop subscription is active
                if not shop.is_subscription_active:
                    # Update shop status to inactive
                    if shop.is_active:
                        shop.is_active = False
                        shop.save()
                    
                    return JsonResponse({
                        'error': 'Shop subscription has expired or is inactive',
                        'code': 'SUBSCRIPTION_EXPIRED',
                        'shop_id': shop.id,
                        'tenant_id': str(shop.tenant_id)
                    }, status=403)
                
                # Ensure shop is active if subscription is valid
                if shop.is_subscription_active and not shop.is_active:
                    shop.is_active = True
                    shop.save()
            
        except (InvalidToken, TokenError, User.DoesNotExist):
            # Invalid token, let DRF handle it
            pass
        except Exception as e:
            # Log the error but don't block the request
            print(f"ShopPlanValidationMiddleware error: {e}")
        
        return self.get_response(request)


class TenantIsolationMiddleware(MiddlewareMixin):
    """Middleware to ensure tenant isolation based on JWT token claims"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        super().__init__(get_response)
    
    def __call__(self, request):
        # Skip for non-API requests
        if not request.path.startswith('/api/'):
            return self.get_response(request)
        
        # Skip for authentication endpoints
        if request.path.startswith('/api/auth/'):
            return self.get_response(request)
        
        # Try to extract tenant information from JWT token
        jwt_auth = JWTAuthentication()
        try:
            auth_result = jwt_auth.authenticate(request)
            if auth_result is not None:
                user, token = auth_result
                
                # Extract tenant information from token
                if hasattr(token, 'payload'):
                    shop_tenant_id = token.payload.get('shop_tenant_id')
                    shop_id = token.payload.get('shop_id')
                    
                    # Add tenant information to request
                    request.tenant_id = shop_tenant_id
                    request.shop_id = shop_id
                    
                    # Verify tenant consistency
                    if user.shop and str(user.shop.tenant_id) != shop_tenant_id:
                        return JsonResponse({
                            'error': 'Tenant mismatch in token',
                            'code': 'TENANT_MISMATCH'
                        }, status=403)
        
        except (InvalidToken, TokenError):
            # Let DRF handle authentication errors
            pass
        except Exception as e:
            print(f"TenantIsolationMiddleware error: {e}")
        
        return self.get_response(request)


class APIResponseMiddleware(MiddlewareMixin):
    """Middleware to standardize API responses"""
    
    def __init__(self, get_response):
        self.get_response = get_response
        super().__init__(get_response)
    
    def process_response(self, request, response):
        # Only process API responses
        if not request.path.startswith('/api/'):
            return response
        
        # Skip if response is already JSON or not from DRF
        if (hasattr(response, 'data') and 
            response['Content-Type'].startswith('application/json')):
            
            try:
                # Add metadata to successful responses
                if 200 <= response.status_code < 300:
                    data = response.data if hasattr(response, 'data') else {}
                    if isinstance(data, dict) and 'timestamp' not in data:
                        from django.utils import timezone
                        response.data = {
                            **data,
                            'timestamp': timezone.now().isoformat(),
                            'success': True
                        }
            except Exception:
                # Don't break the response if metadata addition fails
                pass
        
        return response