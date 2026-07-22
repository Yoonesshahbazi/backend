from django.contrib import admin
from .models import Game

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'console', 'trending', 'featured', 'score')
    list_filter = ('console', 'trending', 'featured')
    search_fields = ('id', 'title', 'title_fa')
