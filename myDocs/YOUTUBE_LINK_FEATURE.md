# YouTube Link Feature Implementation

## Overview

Added YouTube link feature for **Pro users only**. Basic users will NOT see the YouTube link, but all other functionality remains the same.

## Changes Made

### Backend (Django API)

#### 1. **Database Model** - `movie_api/movies/models.py`

- Added `youtube_url` field to `Movie` model:
  ```python
  youtube_url = models.URLField(max_length=500, null=True, blank=True)
  ```
- Field is optional (nullable and blank allowed)
- Supports full YouTube URLs

#### 2. **Database Migration** - `movie_api/movies/migrations/0002_movie_youtube_url.py`

- Already generated and present in the migration folder
- Adds the `youtube_url` column to the Movie table

#### 3. **Serializer** - `movie_api/movies/serializers.py`

- Updated `MovieSerializer` to include `youtube_url` field
- Added custom `get_youtube_url()` method that:
  - Only returns YouTube URL if the requesting user is authenticated
  - Only returns YouTube URL if user is Pro, staff, or superuser
  - Returns `None` for Basic users or unauthenticated users
  - This ensures Basic users cannot access the URL even via API

#### 4. **Admin Interface** - `movie_api/movies/admin.py`

- Updated `MovieAdmin` to display `youtube_url` in:
  - List view (shows YouTube link in admin table)
  - Detail view (organized in "Media" fieldset)
- Admin can easily add/edit YouTube URLs for movies

### Frontend (Laravel)

#### 1. **Movie Detail Page** - `movie-frontend/resources/views/movies/show.blade.php`

- Added YouTube URL variable extraction from API response
- Added conditional YouTube link button:
  - **Visible only for Pro users**: Shows red "Watch on YouTube" button with YouTube icon
  - **Hidden for Basic users**: Not displayed at all
  - **Hidden for unauthenticated users**: Not displayed
- Button opens YouTube link in a new tab
- Uses Tailwind CSS styling for consistency with other buttons

#### 2. **Button Features**

- **Styling**: Red background (#DC2626) matching YouTube brand
- **Icon**: YouTube SVG icon included
- **Position**: Displayed alongside "Add to Favorites" and "Mark as Watched" buttons
- **Target**: Opens link in new tab (`target="_blank"`)

## How It Works - Flow Diagram

```
Basic User:
  └─ Views Movie Details Page
     └─ API returns movie data with youtube_url = null
     └─ No YouTube button displayed
     └─ Can still Add to Favorites and Mark as Watched

Pro User:
  └─ Views Movie Details Page
     └─ API returns movie data with youtube_url = "https://youtube.com/..."
     └─ YouTube button is displayed
     └─ Clicks button → Opens YouTube in new tab
     └─ Can also Add to Favorites and Mark as Watched

Unauthenticated User:
  └─ Views Movie Details Page (public listing)
  └─ API returns movie data with youtube_url = null
  └─ No YouTube button displayed
```

## Sample YouTube URLs

You can use these sample video URLs to test the feature:

1. **Popular Movie Trailers Channel**:

   - https://www.youtube.com/watch?v=dQw4w9WgXcQ (Example)
   - https://www.youtube.com/watch?v=Ks-_Mh1QhMc (Inception Trailer)
   - https://www.youtube.com/watch?v=l44McDlXWKU (The Dark Knight Trailer)

2. **Popular Full Movies (public domain or licensed)**:

   - https://www.youtube.com/watch?v=MZ5SLv-MZME (Public Domain Films)
   - https://www.youtube.com/watch?v=z7kHxy1yHMU (Classic Films)

3. **For Testing**:
   - Add URLs via Django Admin (http://localhost:8000/admin/)
   - Go to Movies → Select a movie → Add YouTube URL in the Media section
   - Save and test on the frontend

## Testing Instructions

### Backend Testing

1. **Start Django Server**:

   ```bash
   cd "d:\Setec\Year4-S1\Python_II\works\Final Exam\final_Project"
   python manage.py runserver
   ```

2. **Add YouTube URLs via Admin**:

   - Navigate to http://localhost:8000/admin/
   - Login with staff/superuser account
   - Go to Movies section
   - Edit any movie and add a YouTube URL in the "Media" section
   - Save changes

3. **Test API Responses**:

   - **As Anonymous User**:

     ```bash
     GET http://localhost:8000/api/movies/
     # Response: youtube_url = null
     ```

   - **As Basic User** (with valid token):

     ```bash
     GET http://localhost:8000/api/movies/ -H "Authorization: Bearer <basic_token>"
     # Response: youtube_url = null
     ```

   - **As Pro User** (with valid token):
     ```bash
     GET http://localhost:8000/api/movies/ -H "Authorization: Bearer <pro_token>"
     # Response: youtube_url = "https://www.youtube.com/watch?v=..."
     ```

### Frontend Testing

1. **Start Laravel Server**:

   ```bash
   cd "d:\Setec\Year4-S1\Python_II\works\Final Exam\final_Project\movie-frontend"
   php -S 127.0.0.1:8001 -t public
   ```

2. **Test as Basic User**:

   - Login with a Basic user account
   - Navigate to any movie detail page
   - **Expected**: "Add to Favorites" and "Mark as Watched" buttons visible
   - **Expected**: NO "Watch on YouTube" button displayed

3. **Test as Pro User**:

   - Login with a Pro user account
   - Navigate to any movie detail page (that has youtube_url set)
   - **Expected**: "Add to Favorites", "Mark as Watched", and "Watch on YouTube" buttons visible
   - **Expected**: YouTube button is red with YouTube icon
   - Click YouTube button → Opens video in new tab

4. **Test as Unauthenticated User**:
   - Logout or use incognito mode
   - Navigate to any movie detail page
   - **Expected**: No YouTube button displayed
   - **Expected**: Login prompt to add to favorites/mark as watched

## Security Notes

1. **Server-Side Validation**: YouTube URLs are hidden at the API level, not just frontend

   - Even if someone manipulates the frontend, they cannot get the URL
   - Django serializer checks user permissions before returning youtube_url

2. **Role-Based Access**:

   - Only Pro/Staff/Superuser accounts can access YouTube URLs
   - Basic users get `null` value from API
   - Unauthenticated users get `null` value from API

3. **No Privilege Escalation**:
   - Basic users cannot bypass the restriction by modifying API requests
   - The serializer always checks user role before including youtube_url

## File Changes Summary

| File                                                    | Change                                          | Type     |
| ------------------------------------------------------- | ----------------------------------------------- | -------- |
| `movie_api/movies/models.py`                            | Added youtube_url field                         | Backend  |
| `movie_api/movies/serializers.py`                       | Added youtube_url serialization with role check | Backend  |
| `movie_api/movies/admin.py`                             | Updated admin to show youtube_url field         | Backend  |
| `movie_api/movies/migrations/0002_movie_youtube_url.py` | Database migration                              | Backend  |
| `movie-frontend/resources/views/movies/show.blade.php`  | Added YouTube link button for Pro users         | Frontend |

## Next Steps (Optional)

1. **Add YouTube link to movie listing page**: Currently only visible on detail page, could be added to the grid view
2. **Add embed functionality**: Instead of linking to YouTube, embed the video player directly
3. **Add video analytics**: Track which users watch which videos
4. **Admin approval workflow**: Require admin approval before YouTube links are public
5. **Bulk import YouTube URLs**: CSV import for multiple movies at once

## Rollback Instructions

If you need to revert these changes:

1. **Remove YouTube button from frontend**:

   - Edit `movie-frontend/resources/views/movies/show.blade.php`
   - Remove the YouTube link section

2. **Revert serializer changes**:

   - Edit `movie_api/movies/serializers.py`
   - Remove youtube_url from fields list
   - Remove get_youtube_url method

3. **Remove model field**:
   - Create new migration: `python manage.py makemigrations`
   - Remove youtube_url field from model
   - Run migration: `python manage.py migrate`
