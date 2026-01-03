from django.contrib import admin
from .models import User, PerevalAdded, PerevalImage

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'fam', 'name', 'phone')
    search_fields = ('email', 'fam', 'name')

@admin.register(PerevalAdded)
class PerevalAddedAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'status', 'date_added')
    list_filter = ('status', 'date_added')
    search_fields = ('title', 'user__email')
    readonly_fields = ('date_added', 'raw_data')

@admin.register(PerevalImage)
class PerevalImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'pereval', 'title', 'date_added')
    search_fields = ('pereval__title', 'title')