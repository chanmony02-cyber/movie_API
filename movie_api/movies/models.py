from django.db import models
from django.conf import settings

class Movie(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_date = models.DateField()
    poster = models.ImageField(upload_to='movies/posters/')
    youtube_url = models.URLField(max_length=500, null=True, blank=True)  # Trailer URL (all users)
    full_video_url = models.URLField(max_length=500, null=True, blank=True)  # Full video URL (Pro users only)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class MovieCategory(models.Model):
    name = models.CharField(max_length=100)
    movies = models.ManyToManyField(Movie, related_name='categories')

    def __str__(self):
        return self.name

    def __str__(self):
        return self.name

class UserMovie(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    watched = models.BooleanField(default=False)
    favorite = models.BooleanField(default=False)
    rating = models.IntegerField(null=True, blank=True)
    watched_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'movie')
