from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth import get_user_model

from .models import Profile

User = get_user_model()


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    fk_name = 'user'
    raw_id_fields = ('referred_by',)
    fields = ('phone', 'avatar', 'referral_code', 'referred_by')


class UserAdmin(DjangoUserAdmin):
    inlines = [ProfileInline]
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'date_joined',
    )


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'phone',
        'referral_code',
        'referred_by',
        'successful_invites',
        'avatar',
    )
    search_fields = ('user__username', 'phone', 'referral_code')
    raw_id_fields = ('referred_by',)
    readonly_fields = ('successful_invites',)

    @admin.display(description='دعوت موفق')
    def successful_invites(self, obj):
        if not obj.user_id:
            return 0
        return Profile.objects.filter(referred_by=obj.user).count()
