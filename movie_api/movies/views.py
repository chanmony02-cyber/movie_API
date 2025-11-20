from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Movie, MovieCategory, UserMovie
from .serializers import MovieSerializer, MovieCategorySerializer, UserMovieSerializer

class IsProUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, 'user_type', None) == 'pro'


class IsPrivilegedUser(permissions.BasePermission):
    """Permission for users allowed to perform privileged actions.

    Privileged users are pro users or staff/superusers.
    Basic users are not considered privileged.
    """
    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return False
        return getattr(user, 'user_type', None) == 'pro' or getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False)

class MovieViewSet(viewsets.ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer

    def get_permissions(self):
        # Allow anyone to list and retrieve movies
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        # If the authenticated user is a basic user, restrict them to
        # only certain actions (they can add favorites and mark watched).
        user = getattr(self.request, 'user', None)
        if user and getattr(user, 'is_authenticated', False) and getattr(user, 'user_type', None) == 'basic':
            # Allow basic users to toggle favorite, mark watched, view their favorites
            # and view their own watch history
            if self.action in ['toggle_favorite', 'mark_watched', 'favorites', 'history']:
                return [permissions.IsAuthenticated()]
            # Basic users are not allowed for other actions
            return [permissions.IsAuthenticated(), IsPrivilegedUser()]
        # Recommended requires authenticated pro users
        if self.action == 'recommended':
            return [permissions.IsAuthenticated(), IsProUser()]
        # Favorites requires authentication
        if self.action == 'favorites':
            return [permissions.IsAuthenticated()]
        # History allows anyone (returns empty for non-authenticated/non-pro users)
        if self.action == 'history':
            return [permissions.AllowAny()]
        # Any other action requires authentication
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = getattr(self.request, 'user', None)
        queryset = Movie.objects.all()
        
        # Filter by category if provided
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(categories__id=category_id)
        
        # Filter by search if provided
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )
        
        # If not authenticated, return all movies (public listing)
        if not user or not getattr(user, 'is_authenticated', False):
            return queryset

        # Basic users can only see a limited number of movies in the list view
        # But they can view details of any movie (retrieve action)
        if getattr(user, 'user_type', None) == 'basic' and self.action == 'list':
            return queryset[:]  # no Limit to movies for basic users in list view

        return queryset

    @action(detail=True, methods=['post'], url_path='mark-watched')
    def mark_watched(self, request, pk=None):
        from django.utils import timezone

        movie = self.get_object()
        user_movie, created = UserMovie.objects.get_or_create(
            user=request.user,
            movie=movie
        )
        user_movie.watched = True
        # set watched_at timestamp so history ordering and presence work
        user_movie.watched_at = timezone.now()
        user_movie.save()
        return Response({'status': 'movie marked as watched'})

    @action(detail=True, methods=['post'], url_path='unmark-watched')
    def unmark_watched(self, request, pk=None):
        """Allow the authenticated user to remove a movie from their watch
        history (mark as unwatched). This clears the watched flag and the
        watched_at timestamp so the movie no longer appears in history.
        """
        movie = self.get_object()
        try:
            user_movie = UserMovie.objects.get(user=request.user, movie=movie)
        except UserMovie.DoesNotExist:
            # Nothing to do if no record exists
            return Response({'status': 'not found in user movies'}, status=status.HTTP_200_OK)

        user_movie.watched = False
        user_movie.watched_at = None
        user_movie.save()
        return Response({'status': 'movie unmarked as watched'})

    @action(detail=True, methods=['post'], url_path='toggle-favorite')
    def toggle_favorite(self, request, pk=None):
        movie = self.get_object()
        user_movie, created = UserMovie.objects.get_or_create(
            user=request.user,
            movie=movie
        )
        user_movie.favorite = not user_movie.favorite
        user_movie.save()
        return Response({
            'status': 'favorite toggled',
            'favorite': user_movie.favorite,
            'movie_id': movie.id
        })

    @action(detail=False, methods=['get'])
    def recommended(self, request):
        if request.user.user_type != 'pro':
            return Response(
                {'error': 'This feature is only available for pro users'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Implement recommendation logic here
        watched_movies = UserMovie.objects.filter(
            user=request.user, 
            watched=True
        ).values_list('movie__categories__id', flat=True)
        
        recommended = Movie.objects.filter(
            categories__id__in=watched_movies
        ).exclude(
            usermovie__user=request.user
        ).distinct()[:5]
        
        return Response(MovieSerializer(recommended, many=True).data)
    
    @action(detail=False, methods=['get'], url_path='favorites')
    def favorites(self, request):
        """Get user's favorite movies"""
        # Ensure user is authenticated
        if not request.user or not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        favorite_usermovies = UserMovie.objects.filter(
            user=request.user,
            favorite=True
        ).select_related('movie')
        favorite_movies = [um.movie for um in favorite_usermovies]
        serializer = MovieSerializer(favorite_movies, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's watch history.

        Allow any authenticated user (basic or pro) to retrieve their
        personal watch history. If the request is unauthenticated return
        an empty list to keep the frontend behavior unchanged.
        """
        # If the user is not authenticated, return an empty list to match
        # how the frontend handles unauthenticated watch history requests.
        if not request.user or not request.user.is_authenticated:
            return Response([])

        watched_usermovies = UserMovie.objects.filter(
            user=request.user,
            watched=True
        ).select_related('movie').order_by('-watched_at')
        watched_movies = [um.movie for um in watched_usermovies]
        serializer = MovieSerializer(watched_movies, many=True)
        return Response(serializer.data)

class MovieCategoryViewSet(viewsets.ModelViewSet):
    queryset = MovieCategory.objects.all()
    serializer_class = MovieCategorySerializer

    def get_permissions(self):
        # Allow anyone to view categories and category movies
        if self.action in ['list', 'retrieve', 'movies']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def movies(self, request, pk=None):
        category = self.get_object()
        user = getattr(request, 'user', None)
        
        movies = category.movies.all()
        # If anonymous, do not apply basic-user limits (show all)
        if user and getattr(user, 'is_authenticated', False) and getattr(user, 'user_type', None) == 'basic':
            movies = movies[:]  # Limit for basic users
            
        return Response(MovieSerializer(movies, many=True).data)

class UserMovieViewSet(viewsets.ModelViewSet):
    serializer_class = UserMovieSerializer
    # Default: authenticated users only, but override for basic users
    # so that basic users can't access privileged endpoints here.
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        user = getattr(self.request, 'user', None)
        # If the user is a basic user, allow only the favorites listing
        # (manipulation like mark-watched / toggle-favorite should go
        # through the MovieViewSet endpoints).
        if user and getattr(user, 'is_authenticated', False) and getattr(user, 'user_type', None) == 'basic':
            # Allow basic users to access favorites and their watch_history
            if self.action in ['favorites', 'watch_history', 'clear_history']:
                return [permissions.IsAuthenticated()]
            return [permissions.IsAuthenticated(), IsPrivilegedUser()]

        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return UserMovie.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def favorites(self, request):
        favorites = self.get_queryset().filter(favorite=True)
        return Response(UserMovieSerializer(favorites, many=True).data)

    @action(detail=False, methods=['get'])
    def watch_history(self, request):
        # Allow any authenticated user to access their watch history. If
        # unauthenticated, return a 401-like empty response (frontend will
        # redirect to login before calling this in most cases).
        if not request.user or not request.user.is_authenticated:
            return Response([], status=status.HTTP_200_OK)

        history = self.get_queryset().filter(watched=True).order_by('-watched_at')
        return Response(UserMovieSerializer(history, many=True).data)

    @action(detail=False, methods=['post'], url_path='clear-history')
    def clear_history(self, request):
        """Clear watched flags for the authenticated user's watch history."""
        user = getattr(request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

        qs = self.get_queryset().filter(watched=True)
        # Reset watched flags and timestamps rather than deleting rows so
        # favorites and ratings remain intact.
        updated = qs.update(watched=False, watched_at=None)
        return Response({'status': 'cleared', 'count': updated})
