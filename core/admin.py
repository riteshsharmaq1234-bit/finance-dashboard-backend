from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin
from .models import User, Record


@admin.register(User)
class UserAdmin(DefaultUserAdmin):
	fieldsets = DefaultUserAdmin.fieldsets + (
		('Role', {'fields': ('role',)}),
	)
	list_display = ('username', 'email', 'role', 'is_active', 'is_staff')


@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
	list_display = ('id', 'type', 'amount', 'category', 'date', 'created_by')
	list_filter = ('type', 'category', 'date')
	search_fields = ('category', 'notes', 'created_by__username')
