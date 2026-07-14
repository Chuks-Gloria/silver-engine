from django.contrib import admin

from .models import Enrollment, SchoolClass, Subject, TeachingAssignment

admin.site.register(SchoolClass)
admin.site.register(Subject)
admin.site.register(Enrollment)
admin.site.register(TeachingAssignment)
