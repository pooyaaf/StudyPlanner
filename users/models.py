from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    # Permission fields (keep existing)
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        help_text=_('The groups this user belongs to.'),
        related_name="custom_user_set",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name="custom_user_set",
        related_query_name="user",
    )

    # Personal info
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    address = models.CharField(_('address'), max_length=255, blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    
    # Educational info
    EDUCATIONAL_LEVELS = [
        ('10', 'دهم'),
        ('11', 'یازدهم'),
        ('12', 'دوازدهم'),
    ]
    educational_level = models.CharField(
        _('educational level'),
        max_length=10,
        choices=EDUCATIONAL_LEVELS,
        blank=False  # Changed to mandatory
    )

    FIELD_STUDY_CHOICES = [
        ('experimental', 'تجربی'),
        ('mathematical', 'ریاضی'),
        ('humanities', 'انسانی'),
        ('none', 'تعیین نشده'),
    ]
    field_study = models.CharField(
        _('field of study'),
        max_length=20,
        choices=FIELD_STUDY_CHOICES,
        default='none'
    )
    
    test_institute = models.CharField(
        _('test institute'), 
        max_length=100, 
        blank=True,
        null=True
    )
    
    # Study performance
    STUDY_LEVELS = [
        ('weak', 'ضعیف'),
        ('normal', 'متوسط'),
        ('strong', 'قوی'),
    ]
    study_level = models.CharField(
        _('study level'),
        max_length=10,
        choices=STUDY_LEVELS,
        default='normal'
    )
    available_time = models.PositiveIntegerField(
        _('available study time (hours)'),
        default=2
    )
    
    # Admin management
    is_approved = models.BooleanField(_('approved'), default=False)
    notes = models.TextField(_('admin notes'), blank=True)

    # New fields for study plans
    assigned_plans = models.ManyToManyField(
        'StudyPlan',
        through='UserStudyPlan',
        through_fields=('user', 'study_plan'),  # Specify which fields to use
        verbose_name=_('assigned study plans'),
        blank=True,
    )


    def __str__(self):
        return f"{self.username} ({self.get_educational_level_display()})"

class StudyPlan(models.Model):
    name = models.CharField(_('plan name'), max_length=100)
    description = models.TextField(_('description'), blank=True)
    
    # Same choices as User model
    educational_level = models.CharField(
        _('educational level'),
        max_length=10,
        choices=User.EDUCATIONAL_LEVELS
    )
    field_study = models.CharField(
        _('field of study'),
        max_length=20,
        choices=User.FIELD_STUDY_CHOICES
    )
    test_institute = models.CharField(
        _('test institute'),
        max_length=100,
        blank=True,
        null=True
    )
    
    plan_data = models.JSONField(_('plan data'))
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('study plan')
        verbose_name_plural = _('study plans')
        ordering = ['educational_level', 'field_study', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_educational_level_display()} - {self.get_field_study_display()})"

class UserStudyPlan(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('user'),
        related_name='user_study_plans'  # Add specific related_name
    )
    study_plan = models.ForeignKey(
        StudyPlan,
        on_delete=models.CASCADE,
        verbose_name=_('study plan')
    )
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('assigned by'),
        related_name='plans_assigned_to_others' 
    )
    assigned_date = models.DateTimeField(_('assigned date'), auto_now_add=True)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        unique_together = ('user', 'study_plan')
        verbose_name = _('user study plan')
        verbose_name_plural = _('user study plans')

    def __str__(self):
        return f"{self.user.username} - {self.study_plan.name}"