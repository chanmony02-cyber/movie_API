from rest_framework import serializers
from .models import Movie, MovieCategory, UserMovie

class MovieSerializer(serializers.ModelSerializer):
    poster = serializers.SerializerMethodField()
    youtube_url = serializers.SerializerMethodField()
    full_video_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Movie
        # fields = '__all__'
        fields = ['id', 'title', 'description', 'release_date', 'poster', 'youtube_url', 'full_video_url']
    
    def get_poster(self, obj):
        if obj.poster:
            # Return relative path for the poster
            return obj.poster.name
        return None
    
    def get_youtube_url(self, obj):
        # Return youtube_url for all authenticated users (both Basic and Pro can watch trailers)
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            user = request.user
            if user and getattr(user, 'is_authenticated', False):
                return obj.youtube_url
        return None
    
    def get_full_video_url(self, obj):
        # Return full_video_url only for Pro users
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            user = request.user
            if user and getattr(user, 'is_authenticated', False):
                if getattr(user, 'user_type', None) == 'pro' or getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False):
                    return obj.full_video_url
        return None
        

class MovieCategorySerializer(serializers.ModelSerializer):
    movies = MovieSerializer(many=True, read_only=True)

    class Meta:
        model = MovieCategory
        fields = '__all__'

class UserMovieSerializer(serializers.ModelSerializer):
    movie = MovieSerializer(read_only=True)

    class Meta:
        model = UserMovie
        fields = '__all__'
        read_only_fields = ('user',)
