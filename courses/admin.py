from django.contrib import admin
from .models import Course, Lesson, LessonMaterial, Enrollment, Progress

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1

class MaterialInline(admin.TabularInline):
    model = LessonMaterial
    extra = 1

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'teacher', 'price_type', 'price', 'is_active']
    list_filter = ['price_type', 'is_active']
    search_fields = ['title', 'teacher__username']
    inlines = [LessonInline]

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order', 'duration_minutes', 'is_free_preview']
    list_filter = ['course', 'is_free_preview']
    inlines = [MaterialInline]

@admin.register(LessonMaterial)
class LessonMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'material_type']
    list_filter = ['material_type']

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at', 'is_paid']
    list_filter = ['is_paid', 'course']

@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'lesson', 'completed', 'progress_percent']
    list_filter = ['completed']
