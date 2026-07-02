from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.conf.urls.i18n import i18n_patterns
import django.views.i18n as i18n_views

# ── Language switcher (session-based, no page reload needed) ──────────────────
urlpatterns = [
    path('i18n/setlang/', i18n_views.set_language, name='set_language'),
]

# ── Main URLs wrapped in i18n_patterns ────────────────────────────────────────
# prefix_default_language=False means English has no /en/ prefix.
# French is accessed via /fr/... automatically by Django.
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.administration.urls')),
    path('students/', include('apps.students.urls')),
    path('parents/', include('apps.parents.urls')),
    path('lecturers/', include('apps.lecturers.urls')),
    path('courses/', include('apps.courses.urls')),
    path('attendance/', include('apps.attendance.urls')),
    path('assignments/', include('apps.assignments.urls')),
    path('exams/', include('apps.examinations.urls')),
    path('grading/', include('apps.grading.urls')),
    path('lms/', include('apps.lms.urls')),
    path('finance/', include('apps.finance.urls')),
    path('subscriptions/', include('apps.subscriptions.urls')),
    path('ai/', include('apps.ai_assistant.urls')),
    path('analytics/', include('apps.analytics.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('communication/', include('apps.communication.urls')),
    path('live-classes/', include('apps.live_classes.urls')),
    path('marks/', include('apps.marks.urls')),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

admin.site.site_header = "SmartLearn Admin — Cameroun"
admin.site.site_title = "SmartLearn"
admin.site.index_title = "Administration de la plateforme"
