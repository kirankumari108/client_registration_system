from django.contrib import admin
from .models import Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('client_id', 'full_name', 'email', 'phone', 'company', 'status', 'created_at')
    list_filter = ('status', 'country', 'created_at')
    search_fields = ('client_id', 'full_name', 'email', 'phone', 'company')
    ordering = ('-created_at',)
    list_per_page = 25
    fieldsets = (
        ('Identity', {'fields': ('client_id', 'full_name', 'email', 'phone')}),
        ('Company & Location', {'fields': ('company', 'address', 'city', 'country')}),
        ('Status & Notes', {'fields': ('status', 'notes')}),
    )

admin.site.site_header = 'Client Registration Admin'
admin.site.site_title = 'Client Registration'
admin.site.index_title = 'Management'
