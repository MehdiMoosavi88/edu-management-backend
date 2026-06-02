from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Course(models.Model):
    """مدل دوره آموزشی"""
    PRICE_TYPE_CHOICES = (
        ('free', 'رایگان'),
        ('paid', 'پولی'),
    )
    title = models.CharField(max_length=200, verbose_name="عنوان دوره")
    description = models.TextField(verbose_name="توضیحات")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='courses_taught',
        limit_choices_to={'role': 'teacher'},
        verbose_name="استاد"
    )
    price_type = models.CharField(max_length=10, choices=PRICE_TYPE_CHOICES, default='free', verbose_name="نوع قیمت")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="قیمت (تومان)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "دوره"
        verbose_name_plural = "دوره‌ها"

    def __str__(self):
        return self.title

    def is_free(self):
        return self.price_type == 'free'


class Lesson(models.Model):
    """مدل درس‌های هر دوره"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons', verbose_name="دوره")
    title = models.CharField(max_length=200, verbose_name="عنوان درس")
    description = models.TextField(blank=True, verbose_name="توضیحات درس")
    order = models.PositiveIntegerField(default=0, verbose_name="ترتیب درس")
    duration_minutes = models.PositiveIntegerField(default=0, verbose_name="مدت زمان (دقیقه)")
    is_free_preview = models.BooleanField(default=False, verbose_name="پیش‌نمایش رایگان")

    class Meta:
        ordering = ['order', 'id']
        unique_together = ['course', 'order']
        verbose_name = "درس"
        verbose_name_plural = "درس‌ها"

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class LessonMaterial(models.Model):
    """مدل فایل‌های محتوای درس (صوتی، تصویری، متنی، PDF)"""
    MATERIAL_TYPE_CHOICES = (
        ('video', 'ویدئو'),
        ('audio', 'صوتی'),
        ('text', 'متن'),
        ('pdf', 'PDF'),
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='materials', verbose_name="درس")
    title = models.CharField(max_length=200, verbose_name="عنوان محتوا")
    material_type = models.CharField(max_length=10, choices=MATERIAL_TYPE_CHOICES, verbose_name="نوع محتوا")
    # فایل یا متن:
    file = models.FileField(upload_to='course_materials/%Y/%m/', blank=True, null=True, verbose_name="فایل")
    text_content = models.TextField(blank=True, null=True, verbose_name="متن محتوا")
    # برای ویدئو می‌توانیم لینک یوتیوب هم داشته باشیم
    video_url = models.URLField(blank=True, null=True, verbose_name="لینک ویدئو (یوتیوب و ...)")

    class Meta:
        verbose_name = "محتوا"
        verbose_name_plural = "محتواهای درس"

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


class Enrollment(models.Model):
    """ثبت‌نام دانشجو در دوره"""
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='enrollments',
        limit_choices_to={'role': 'student'},
        verbose_name="دانشجو"
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments', verbose_name="دوره")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False, verbose_name="وضعیت پرداخت")  # برای دوره‌های پولی
    payment_date = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ['student', 'course']
        verbose_name = "ثبت‌نام"
        verbose_name_plural = "ثبت‌نام‌ها"

    def __str__(self):
        return f"{self.student.username} -> {self.course.title}"


class Progress(models.Model):
    """پیشرفت دانشجو در هر درس"""
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='progresses', verbose_name="ثبت‌نام")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progresses', verbose_name="درس")
    completed = models.BooleanField(default=False, verbose_name="تکمیل شده")
    completed_at = models.DateTimeField(blank=True, null=True)
    last_watched = models.DateTimeField(auto_now=True, verbose_name="آخرین بازدید")
    # درصد پیشرفت
    progress_percent = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="درصد پیشرفت"
    )

    class Meta:
        unique_together = ['enrollment', 'lesson']
        verbose_name = "پیشرفت"
        verbose_name_plural = "پیشرفت‌ها"

    def __str__(self):
        status = "✓" if self.completed else "◌"
        return f"{self.enrollment.student.username}: {self.lesson.title} {status}"
