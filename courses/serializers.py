# courses/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Course, Lesson, LessonMaterial, Enrollment, Progress

User = get_user_model()

class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role']

class LessonMaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonMaterial
        fields = ['id', 'title', 'material_type', 'file', 'text_content', 'video_url']

class LessonSerializer(serializers.ModelSerializer):
    materials = LessonMaterialSerializer(many=True, read_only=True)
    is_completed = serializers.SerializerMethodField()  # برای دانشجو: آیا این درس کامل شده؟

    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'order', 'duration_minutes', 
                  'is_free_preview', 'materials', 'is_completed']

    def get_is_completed(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated and request.user.role == 'student':
            # بررسی می‌کنیم آیا دانشجو این درس را تکمیل کرده
            progress = Progress.objects.filter(
                enrollment__student=request.user,
                enrollment__course=obj.course,
                lesson=obj,
                completed=True
            ).first()
            return bool(progress)
        return None

class CourseListSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.username', read_only=True)
    enrollment_count = serializers.SerializerMethodField()
    is_enrolled = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'teacher_name', 'price_type', 'price', 
                  'created_at', 'is_active', 'enrollment_count', 'is_enrolled']

    def get_enrollment_count(self, obj):
        return obj.enrollments.count()

    def get_is_enrolled(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated and request.user.role == 'student':
            return Enrollment.objects.filter(student=request.user, course=obj).exists()
        return False

class CourseDetailSerializer(serializers.ModelSerializer):
    teacher = UserSimpleSerializer(read_only=True)
    lessons = LessonSerializer(many=True, read_only=True)
    enrollment_count = serializers.IntegerField(source='enrollments.count', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'teacher', 'price_type', 'price',
                  'created_at', 'updated_at', 'is_active', 'lessons', 'enrollment_count']

class CourseWriteSerializer(serializers.ModelSerializer):
    """برای ایجاد/ویرایش دوره توسط استاد"""
    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'price_type', 'price', 'is_active']

    def validate(self, data):
        if data.get('price_type') == 'paid' and data.get('price', 0) <= 0:
            raise serializers.ValidationError({"price": "برای دوره پولی باید قیمت بزرگتر از صفر وارد کنید."})
        return data

class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title', read_only=True)
    student_username = serializers.CharField(source='student.username', read_only=True)
    progress_percent = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'course_title', 'student', 'student_username', 
                  'enrolled_at', 'is_paid', 'progress_percent']
        read_only_fields = ['student', 'enrolled_at']

    def get_progress_percent(self, obj):
        # محاسبه درصد پیشرفت بر اساس تعداد دروس تکمیل شده
        total_lessons = obj.course.lessons.count()
        if total_lessons == 0:
            return 0
        completed_lessons = Progress.objects.filter(enrollment=obj, completed=True).count()
        return int((completed_lessons / total_lessons) * 100)

class ProgressSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)

    class Meta:
        model = Progress
        fields = ['id', 'lesson', 'lesson_title', 'completed', 'completed_at', 'progress_percent']
        read_only_fields = ['enrollment', 'completed_at']