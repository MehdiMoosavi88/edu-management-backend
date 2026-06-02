from django.http import JsonResponse

def home(request):
    return JsonResponse({"message": "Education Management API is running. Use /admin/ or /api/ endpoints."})