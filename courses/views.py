from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, extend_schema_view
from .models import Course, Lesson, LessonMaterial, Enrollment, Progress
from .serializers import (
    CourseListSerializer, CourseDetailSerializer, CourseWriteSerializer,
    LessonSerializer, LessonMaterialSerializer, EnrollmentSerializer, ProgressSerializer
)
from .permissions import IsTeacher, IsStudentOrReadOnly
from django.utils import timezone

class CourseViewSet(viewsets.ModelViewSet):
    """
    مدیریت دوره‌ها:
    - لیست همه دوره‌ها (با فیلتر رایگان/پولی)
    - مشاهده جزئیات دوره (دروس و محتوا)
    - ایجاد/ویرایش/حذف فقط برای استادان
    """
    queryset = Course.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsTeacher]

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            if self.action == 'list':
                return CourseListSerializer
            return CourseDetailSerializer
        return CourseWriteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        # فیلتر بر اساس نوع قیمت
        price_type = self.request.query_params.get('price_type')
        if price_type in ['free', 'paid']:
            queryset = queryset.filter(price_type=price_type)
        # فیلتر بر اساس استاد
        teacher_id = self.request.query_params.get('teacher')
        if teacher_id:
            queryset = queryset.filter(teacher_id=teacher_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def enroll(self, request, pk=None):
        """ثبت‌نام دانشجو در دوره"""
        course = self.get_object()
        user = request.user
        if user.role != 'student':
            raise PermissionDenied("فقط دانشجویان می‌توانند در دوره ثبت‌نام کنند.")
        if Enrollment.objects.filter(student=user, course=course).exists():
            return Response({"detail": "شما قبلاً در این دوره ثبت‌نام کرده‌اید."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        # بررسی پرداخت (برای نمونه، در فاز اول فرض می‌کنیم پرداخت بلافاصله انجام می‌شود)
        is_paid = course.price_type == 'free'  # برای دوره پولی نیاز به درگاه پرداخت داریم، در فاز اول false
        enrollment = Enrollment.objects.create(student=user, course=course, is_paid=is_paid)
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)

class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    """نمایش دروس یک دوره (فقط خواندنی)"""
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        course_id = self.request.query_params.get('course')
        if course_id:
            return Lesson.objects.filter(course_id=course_id)
        return Lesson.objects.none()

    def retrieve(self, request, *args, **kwargs):
        lesson = self.get_object()
        # بررسی دسترسی به محتوای درس (اگر دوره رایگان یا دانشجو ثبت‌نام کرده یا پیش‌نمایش)
        course = lesson.course
        user = request.user
        if not user.is_authenticated:
            if lesson.is_free_preview:
                return Response(self.get_serializer(lesson).data)
            raise PermissionDenied("برای مشاهده این درس باید وارد شوید.")
        if user.role == 'student':
            is_enrolled = Enrollment.objects.filter(student=user, course=course).exists()
            if not is_enrolled and not lesson.is_free_preview:
                raise PermissionDenied("شما در این دوره ثبت‌نام نکرده‌اید.")
        return Response(self.get_serializer(lesson).data)

class ProgressViewSet(viewsets.GenericViewSet):
    """مدیریت پیشرفت دانشجو در دروس"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProgressSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role != 'student':
            return Progress.objects.none()
        return Progress.objects.filter(enrollment__student=user)

    @action(detail=False, methods=['post'])
    def mark_complete(self, request):
        """علامت زدن یک درس به عنوان تکمیل شده"""
        lesson_id = request.data.get('lesson_id')
        if not lesson_id:
            raise ValidationError({"lesson_id": "این فیلد الزامی است."})
        lesson = get_object_or_404(Lesson, id=lesson_id)
        user = request.user
        if user.role != 'student':
            raise PermissionDenied("فقط دانشجویان می‌توانند پیشرفت را ثبت کنند.")
        enrollment = get_object_or_404(Enrollment, student=user, course=lesson.course)
        progress, created = Progress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
        if not progress.completed:
            progress.completed = True
            progress.completed_at = timezone.now()
            progress.progress_percent = 100
            progress.save()
        return Response(ProgressSerializer(progress).data)

    @action(detail=False, methods=['get'])
    def my_progress(self, request):
        """دریافت وضعیت پیشرفت در همه دوره‌های دانشجو"""
        user = request.user
        enrollments = Enrollment.objects.filter(student=user)
        data = []
        for enc in enrollments:
            total_lessons = enc.course.lessons.count()
            completed_lessons = Progress.objects.filter(enrollment=enc, completed=True).count()
            percent = (completed_lessons / total_lessons * 100) if total_lessons else 0
            data.append({
                "course_id": enc.course.id,
                "course_title": enc.course.title,
                "enrolled_at": enc.enrolled_at,
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "progress_percent": percent
            })
        return Response(data)
