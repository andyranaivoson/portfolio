from django.contrib import admin

from .models import (
    ContactMessage,
    Education,
    Experience,
    Project,
    ProjectImage,
    SiteProfile,
    Skill,
    Technology,
)

admin.site.site_header = "Administration du portfolio"
admin.site.site_title = "Portfolio"
admin.site.index_title = "Gérer mon portfolio"


@admin.register(SiteProfile)
class SiteProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Identité", {"fields": ("first_name", "last_name", "initials", "headline", "tagline")}),
        ("Photo et CV", {"fields": ("photo", "photo_alt", "cv_file")}),
        (
            "À propos",
            {
                "fields": (
                    "about_text",
                    "developer_profile",
                    "academic_background",
                    "current_education",
                    "career_goals",
                    "interests",
                )
            },
        ),
        ("Contact", {"fields": ("contact_email", "linkedin_url", "github_url")}),
    )

    def has_add_permission(self, request):
        return not SiteProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_featured", "is_published", "display_order", "created_at")
    list_editable = ("is_featured", "is_published", "display_order")
    list_filter = ("category", "is_featured", "is_published", "technologies")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("technologies",)
    inlines = [ProjectImageInline]
    fieldsets = (
        ("Carte du projet", {"fields": ("title", "slug", "description", "category", "technologies", "image", "image_alt")}),
        ("Page de détail", {"fields": ("long_description", "objectives", "problem_statement", "features", "challenges", "solutions")}),
        ("Liens", {"fields": ("github_url", "live_url")}),
        ("Publication", {"fields": ("created_at", "is_featured", "is_published", "display_order")}),
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "short_label", "display_order")
    list_editable = ("display_order",)
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "experience_type", "start_date", "end_date")
    list_filter = ("experience_type",)
    date_hierarchy = "start_date"


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("degree", "institution", "start_date", "end_date")
    date_hierarchy = "start_date"


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "created_at", "is_read")
    list_filter = ("is_read", "created_at")
    list_editable = ("is_read",)
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("name", "email", "subject", "message", "created_at")
    actions = ["mark_as_read", "mark_as_unread"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Marquer comme lus")
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description="Marquer comme non lus")
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
