from django.contrib import admin
from .models import Movie, MovieCategory, UserMovie

class MovieCategoryInline(admin.TabularInline):
    model = MovieCategory.movies.through
    extra = 1
    verbose_name = 'Category'
    verbose_name_plural = 'Categories'

@admin.register(MovieCategory)
class MovieCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'movie_count')
    search_fields = ('name',)
    
    # many to many relationship count
    def movie_count(self, obj):
        return obj.movies.count()
    # Display the number of movies in this category
    movie_count.short_description = 'Number of Movies'


@admin.register(UserMovie)
class UserMovieAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie','watched', 'favorite','rating')
    search_fields = ('user__username', 'movie__title')

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'release_date', 'youtube_url', 'created_at', 'updated_at')
    search_fields = ('title', 'description')
    list_filter = ('release_date', 'created_at')
    date_hierarchy = 'release_date'
    ordering = ('-release_date',)
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'release_date', 'poster')
        }),
        ('Media', {
            'fields': ('youtube_url','full_video_url')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    inlines = [MovieCategoryInline]
    readonly_fields = ('created_at', 'updated_at')
