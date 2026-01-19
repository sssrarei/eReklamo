from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.http import urlencode
from .models import Complaint, Suggestion, Category, ComplaintStatusHistory, Personnel
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin, GroupAdmin



def barangay_staff(user):
    try:
        return user.personnel.role == Personnel.ROLE_STAFF
    except:
        return False


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "user",
        "short_description",
        "category",
        "status",
        "date_submitted",
        "photo_preview",
    )
    list_filter = ("status", "date_submitted", "category")
    search_fields = ("title", "description", "user__username")
    list_editable = ("status",)
    ordering = ("-date_submitted",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if barangay_staff(request.user):
            return qs.only("id", "title", "description", "status", "date_submitted", "photo", "user")
        return qs

    def has_view_permission(self, request, obj=None):
        return True if request.user.is_staff else False

    def has_change_permission(self, request, obj=None):
        return True if request.user.is_staff else False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def short_description(self, obj):
        return obj.description[:75] + "..." if len(obj.description) > 75 else obj.description
    short_description.short_description = "Description"

    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="80" style="border-radius:5px;" />', obj.photo.url)
        return "No Photo"
    photo_preview.short_description = "Preview"



class ComplaintInline(admin.TabularInline):
    model = Complaint
    fields = ("title", "status", "date_submitted")
    readonly_fields = ("title", "status", "date_submitted")
    extra = 0
    can_delete = False
    show_change_link = True



@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "complaint_count", "created_at", "view_complaints_link")
    search_fields = ("name",)
    ordering = ("name",)
    inlines = [ComplaintInline]

    def complaint_count(self, obj):
        return obj.complaints.count()
    complaint_count.short_description = "Total Complaints"

    def view_complaints_link(self, obj):
        url = (
            reverse("admin:ereklamo_app_complaint_changelist")
            + "?"
            + urlencode({"category__id": f"{obj.id}"})
        )
        return format_html('<a href="{}"><b>View</b></a>', url)

    def has_module_permission(self, request):
        return False if barangay_staff(request.user) else True



@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "suggestion", "date_submitted")
    search_fields = ("user__username", "suggestion")
    ordering = ("-date_submitted",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False



@admin.register(ComplaintStatusHistory)
class ComplaintStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "complaint",
        "previous_status",
        "new_status",
        "changed_by",
        "timestamp",
    )
    search_fields = ("complaint__title", "changed_by__username")
    ordering = ("-timestamp",)

    def has_module_permission(self, request):
        return False if barangay_staff(request.user) else True



@admin.register(Personnel)
class PersonnelAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user_link",
        "full_name",
        "role",
        "active_indicator",
        "last_active",
    )
    search_fields = ("user__username", "full_name")
    ordering = ("-last_active",)

    def has_module_permission(self, request):
        return False if barangay_staff(request.user) else True

    def user_link(self, obj):
        if obj.user:
            return format_html("<strong>{}</strong>", obj.user.username)
        return "(no user)"
    user_link.short_description = "User"

    def active_indicator(self, obj):
        return obj.active_status_display()
    active_indicator.short_description = "Status"



class HiddenUserAdmin(UserAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser



class HiddenGroupAdmin(GroupAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser



admin.site.unregister(User)
admin.site.unregister(Group)


admin.site.register(User, HiddenUserAdmin)
admin.site.register(Group, HiddenGroupAdmin)
