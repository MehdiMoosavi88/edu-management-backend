# courses/permissions.py
from rest_framework import permissions

class IsTeacher(permissions.BasePermission):
    """فقط استادان می‌توانند ایجاد/ویرایش/حذف کنند"""
    def has_permission(self, request, view):
        if view.action in ['create', 'update', 'partial_update', 'destroy']:
            return request.user.is_authenticated and request.user.role == 'teacher'
        return True

    def has_object_permission(self, request, view, obj):
        if view.action in ['update', 'partial_update', 'destroy']:
            if hasattr(obj, 'teacher'):
                return obj.teacher == request.user
        return True

class IsStudentOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role == 'student'
    
class IsEnrolledOrFreePreview(permissions.BasePermission):
    """
    دسترسی به درس: اگر دانشجو در دوره ثبت‌نام کرده باشد یا درس پیش‌نمایش رایگان داشته باشد.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            # درس از نوع Lesson است
            course = obj.course
            if obj.is_free_preview:
                return True
            if request.user.is_authenticated and request.user.role == 'student':
                from .models import Enrollment
                return Enrollment.objects.filter(student=request.user, course=course).exists()
        return False