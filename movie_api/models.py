"""
Aggregate model exports for convenience.

These are thin re-exports of models defined in the subpackages
(`movie_api.authentication`, `movie_api.movies`, `movie_api.subscription`).

IMPORTANT: the real model definitions and migrations remain in the
subpackages. This file only re-exports them so you can import
`from movie_api.models import Movie, CustomUser` if you prefer.
"""

from movie_api.authentication.models import CustomUser
from movie_api.movies.models import Movie, MovieCategory, UserMovie
from movie_api.subscription.models import Subscription, Payment

__all__ = [
	'CustomUser',
	'Movie', 'MovieCategory', 'UserMovie',
	'Subscription', 'Payment',
]
