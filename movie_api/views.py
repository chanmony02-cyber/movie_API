"""
Aggregate view exports for convenience.

These re-export the viewsets defined in the subpackages so callers can
import from `movie_api.views` if desired. The real view code lives in
the subpackages and remains the canonical implementation.
"""

from movie_api.authentication.views import AuthViewSet
from movie_api.movies.views import (
	MovieViewSet, MovieCategoryViewSet, UserMovieViewSet,
)
from movie_api.subscription.views import SubscriptionViewSet

__all__ = [
	'AuthViewSet',
	'MovieViewSet', 'MovieCategoryViewSet', 'UserMovieViewSet',
	'SubscriptionViewSet',
]
