# Flutter Mobile App Development Guide

## Building a Movie App with Django REST API Backend

This guide outlines the complete process for creating a Flutter mobile application that integrates with your Django REST API.

---

## 📋 Table of Contents

1. [Project Setup](#1-project-setup)
2. [Dependencies & Packages](#2-dependencies--packages)
3. [Project Structure](#3-project-structure)
4. [Core Configuration](#4-core-configuration)
5. [Data Models](#5-data-models)
6. [API Service Layer](#6-api-service-layer)
7. [Authentication Flow](#7-authentication-flow)
8. [State Management](#8-state-management)
9. [UI Screens](#9-ui-screens)
10. [Navigation](#10-navigation)
11. [Error Handling](#11-error-handling)
12. [Image Handling](#12-image-handling)
13. [Testing Strategy](#13-testing-strategy)
14. [Build & Deployment](#14-build--deployment)

---

## 1. Project Setup

### Step 1.1: Create Flutter Project

```bash
flutter create movie_app
cd movie_app
```

### Step 1.2: Choose Flutter SDK Version

- Use Flutter SDK 3.0+ (stable channel recommended)
- Ensure Dart SDK 2.17+

### Step 1.3: Project Configuration

- Update `pubspec.yaml` with app name, description, version
- Configure Android/iOS package names
- Set up app icons and splash screens

---

## 2. Dependencies & Packages

### Essential Packages to Add:

**HTTP & API:**

- `http: ^1.1.0` - HTTP client for API calls
- `dio: ^5.3.0` - Advanced HTTP client (alternative to http, better for interceptors)

**State Management:**

- `provider: ^6.0.5` - State management (recommended for beginners)
- OR `bloc: ^8.1.0` + `flutter_bloc: ^8.1.0` - BLoC pattern (more structured)
- OR `riverpod: ^2.4.0` - Modern state management

**Local Storage:**

- `shared_preferences: ^2.2.0` - Store tokens, user preferences
- `flutter_secure_storage: ^9.0.0` - Secure storage for JWT tokens

**Authentication:**

- `jwt_decoder: ^2.0.1` - Decode JWT tokens to check expiration

**UI Components:**

- `cached_network_image: ^3.3.0` - Load and cache movie posters
- `flutter_spinkit: ^5.1.0` - Loading indicators
- `fluttertoast: ^8.2.0` - Toast messages
- `shimmer: ^3.0.0` - Loading placeholders

**Navigation:**

- `go_router: ^12.0.0` - Declarative routing (recommended)
- OR `auto_route: ^7.0.0` - Code generation routing

**Form Validation:**

- `email_validator: ^2.1.17` - Email validation

**Deep Linking (for email verification):**

- `uni_links: ^0.5.1` - Handle deep links from email verification

**Dependency Injection:**

- `get_it: ^7.6.0` - Service locator pattern

**JSON Serialization:**

- `json_annotation: ^4.8.1` - Annotations for models
- `json_serializable: ^6.7.0` - Code generation for JSON

**Environment Variables:**

- `flutter_dotenv: ^5.1.0` - Load environment variables

---

## 3. Project Structure

### Recommended Folder Structure:

```
lib/
├── main.dart
├── app.dart
├── config/
│   ├── api_config.dart
│   ├── app_config.dart
│   └── routes.dart
├── core/
│   ├── constants/
│   │   └── app_constants.dart
│   ├── errors/
│   │   └── exceptions.dart
│   ├── network/
│   │   ├── api_client.dart
│   │   ├── api_interceptor.dart
│   │   └── network_info.dart
│   └── storage/
│       ├── secure_storage.dart
│       └── shared_prefs.dart
├── data/
│   ├── models/
│   │   ├── user_model.dart
│   │   ├── movie_model.dart
│   │   ├── category_model.dart
│   │   ├── subscription_model.dart
│   │   └── auth_response_model.dart
│   └── repositories/
│       ├── auth_repository.dart
│       ├── movie_repository.dart
│       └── subscription_repository.dart
├── domain/
│   ├── entities/
│   │   ├── user.dart
│   │   ├── movie.dart
│   │   └── subscription.dart
│   └── usecases/
│       ├── login_usecase.dart
│       ├── register_usecase.dart
│       └── get_movies_usecase.dart
├── presentation/
│   ├── providers/ (if using Provider)
│   │   ├── auth_provider.dart
│   │   ├── movie_provider.dart
│   │   └── subscription_provider.dart
│   ├── screens/
│   │   ├── auth/
│   │   │   ├── login_screen.dart
│   │   │   ├── register_screen.dart
│   │   │   ├── forgot_password_screen.dart
│   │   │   ├── reset_password_screen.dart
│   │   │   └── email_verification_screen.dart
│   │   ├── movies/
│   │   │   ├── movie_list_screen.dart
│   │   │   ├── movie_detail_screen.dart
│   │   │   ├── favorites_screen.dart
│   │   │   └── watch_history_screen.dart
│   │   ├── subscription/
│   │   │   ├── subscription_screen.dart
│   │   │   └── payment_screen.dart
│   │   ├── profile/
│   │   │   └── profile_screen.dart
│   │   └── home/
│   │       └── home_screen.dart
│   ├── widgets/
│   │   ├── movie_card.dart
│   │   ├── loading_widget.dart
│   │   ├── error_widget.dart
│   │   └── custom_button.dart
│   └── theme/
│       ├── app_theme.dart
│       └── app_colors.dart
└── utils/
    ├── validators.dart
    ├── helpers.dart
    └── extensions.dart
```

---

## 4. Core Configuration

### Step 4.1: API Configuration

Create `lib/config/api_config.dart`:

- Base URL: `http://your-django-server.com/api/` (or `http://10.0.2.2:8000/api/` for Android emulator)
- Endpoints constants
- Timeout settings
- Headers configuration

### Step 4.2: Environment Variables

Create `.env` file:

```
API_BASE_URL=http://your-server.com/api/
FRONTEND_URL=yourapp://
```

### Step 4.3: Secure Storage Setup

- Configure `flutter_secure_storage` for Android/iOS
- Store access_token and refresh_token securely

---

## 5. Data Models

### Step 5.1: Create Model Classes

**User Model:**

- id, email, username, user_type, is_verified, is_disabled
- Use `json_serializable` for fromJson/toJson

**Movie Model:**

- id, title, description, release_date, poster (URL), created_at, updated_at
- Handle poster URL construction (base URL + poster path)

**Auth Response Model:**

- access, refresh tokens

**Subscription Model:**

- user, subscription_type, payment_provider, is_active, start_date, end_date

**Category Model:**

- id, name, movies (list)

**UserMovie Model:**

- user, movie, watched, favorite, rating, watched_at

### Step 5.2: JSON Serialization

- Add `@JsonSerializable()` annotations
- Run `flutter pub run build_runner build` to generate code

---

## 6. API Service Layer

### Step 6.1: API Client Setup

**Create Base API Client:**

- Use Dio or http package
- Configure base URL, headers, interceptors
- Add request/response logging
- Handle timeouts

**Interceptors:**

- **Request Interceptor:** Add JWT token to Authorization header
- **Response Interceptor:** Handle 401 errors, auto-refresh token
- **Error Interceptor:** Parse and format error messages

### Step 6.2: Repository Pattern

**Auth Repository:**

- `register(email, username, password, user_type)`
- `login(email, password)`
- `verifyEmail(token)`
- `forgotPassword(email)`
- `resetPassword(token, newPassword)`
- `logout()`
- `refreshToken()`

**Movie Repository:**

- `getMovies()` - List all movies (respects user_type limits)
- `getMovieById(id)`
- `markWatched(movieId)`
- `toggleFavorite(movieId)`
- `getRecommended()` - Pro users only
- `getFavorites()`
- `getWatchHistory()` - Pro users only

**Category Repository:**

- `getCategories()`
- `getCategoryById(id)`
- `getMoviesByCategory(categoryId)`

**Subscription Repository:**

- `createSubscription(subscriptionType)`
- `getSubscription()`
- `cancelSubscription()`

### Step 6.3: Error Handling

- Create custom exception classes
- Map HTTP status codes to user-friendly messages
- Handle network errors, timeout errors, server errors

---

## 7. Authentication Flow

### Step 7.1: Token Management

**Token Storage:**

- Store access_token in secure storage
- Store refresh_token in secure storage
- Check token expiration before API calls

**Token Refresh Logic:**

- Intercept 401 responses
- Automatically refresh token using refresh_token
- Retry original request with new token
- If refresh fails, redirect to login

### Step 7.2: Authentication State

**Auth State Management:**

- Track: isAuthenticated, currentUser, isLoading
- Listen to auth state changes
- Persist auth state across app restarts

**Login Flow:**

1. User enters email/password
2. Call login API
3. Store tokens
4. Fetch user profile (optional)
5. Navigate to home screen

**Registration Flow:**

1. User enters email, username, password, user_type
2. Call register API
3. Show "Check your email" message
4. Handle deep link for email verification
5. Call verifyEmail API with token from deep link
6. Auto-login or redirect to login

**Email Verification Deep Link:**

- Configure app scheme (e.g., `yourapp://verify-email?token=...`)
- Handle deep link in app
- Extract token and call verifyEmail API

**Password Reset Flow:**

1. User enters email on forgot password screen
2. Call forgotPassword API
3. Show "Check your email" message
4. Handle deep link for password reset
5. User enters new password
6. Call resetPassword API with token

### Step 7.3: Protected Routes

- Create auth guard/middleware
- Check authentication before accessing protected screens
- Redirect to login if not authenticated

---

## 8. State Management

### Option A: Provider (Recommended for Beginners)

**Auth Provider:**

- State: user, isAuthenticated, isLoading
- Methods: login(), register(), logout(), refreshToken()

**Movie Provider:**

- State: movies, favorites, watchHistory, isLoading
- Methods: loadMovies(), markWatched(), toggleFavorite(), getRecommended()

**Subscription Provider:**

- State: subscription, isLoading
- Methods: createSubscription(), cancelSubscription(), loadSubscription()

### Option B: BLoC Pattern (More Structured)

**Auth BLoC:**

- Events: LoginEvent, RegisterEvent, LogoutEvent
- States: AuthInitial, AuthLoading, AuthSuccess, AuthError

**Movie BLoC:**

- Events: LoadMoviesEvent, MarkWatchedEvent, ToggleFavoriteEvent
- States: MovieInitial, MovieLoading, MovieLoaded, MovieError

### Option C: Riverpod (Modern Approach)

- Similar structure to Provider but with compile-time safety
- Better for larger apps

---

## 9. UI Screens

### Step 9.1: Authentication Screens

**Login Screen:**

- Email input field
- Password input field (with show/hide toggle)
- Login button
- "Forgot Password?" link
- "Don't have account? Register" link
- Loading indicator during login
- Error message display

**Register Screen:**

- Email input
- Username input
- Password input
- Confirm password input
- User type selector (Basic/Pro)
- Register button
- Form validation

**Email Verification Screen:**

- Show verification status
- "Resend verification email" option
- Handle deep link automatically

**Forgot Password Screen:**

- Email input
- Submit button
- Success message

**Reset Password Screen:**

- New password input
- Confirm password input
- Submit button
- Handle token from deep link

### Step 9.2: Main App Screens

**Home Screen:**

- Bottom navigation bar
- Featured movies section
- Categories section
- Quick access to favorites

**Movie List Screen:**

- Grid or list view of movies
- Pull-to-refresh
- Infinite scroll (if needed)
- Search functionality
- Filter by category
- Show "Upgrade to Pro" banner for basic users

**Movie Detail Screen:**

- Movie poster (full width)
- Title, description, release date
- Mark as watched button
- Favorite button (heart icon)
- Rating (if implemented)
- Related movies section
- Categories tags

**Favorites Screen:**

- List of favorited movies
- Empty state message
- Remove from favorites option

**Watch History Screen (Pro Only):**

- List of watched movies
- Sort by date
- Show "Pro Feature" badge
- Upgrade prompt for basic users

**Categories Screen:**

- List of all categories
- Tap category to see movies
- Category icons/images

**Profile Screen:**

- User info (email, username, user_type)
- Subscription status
- Upgrade to Pro button (if basic user)
- Manage subscription (if pro user)
- Logout button
- Settings

**Subscription Screen:**

- Current subscription status
- Subscription type (Basic/Pro)
- Features comparison
- Upgrade button
- Cancel subscription option
- Payment history (if available)

### Step 9.3: Common Widgets

**Movie Card:**

- Poster image
- Title
- Release date
- Favorite icon overlay
- Watched badge

**Loading Widget:**

- Shimmer effect or spinner
- Skeleton screens

**Error Widget:**

- Error message
- Retry button
- Empty state illustrations

---

## 10. Navigation

### Step 10.1: Route Configuration

**Using go_router:**

- Define routes for all screens
- Set up route guards for protected routes
- Handle deep links
- Configure navigation transitions

**Route Structure:**

- `/login` - Login screen
- `/register` - Register screen
- `/home` - Home screen (protected)
- `/movies` - Movie list (protected)
- `/movies/:id` - Movie detail (protected)
- `/favorites` - Favorites (protected)
- `/history` - Watch history (protected, pro only)
- `/profile` - Profile (protected)
- `/subscription` - Subscription (protected)
- `/verify-email` - Email verification (handles deep link)
- `/reset-password` - Password reset (handles deep link)

### Step 10.2: Navigation Flow

**Unauthenticated:**

- Login → Register
- Login → Forgot Password
- Deep links → Verify Email / Reset Password

**Authenticated:**

- Home → Movies → Movie Detail
- Home → Categories → Category Movies
- Home → Favorites
- Home → Profile → Subscription
- Profile → Logout → Login

---

## 11. Error Handling

### Step 11.1: Error Types

**Network Errors:**

- No internet connection
- Timeout errors
- Server unavailable

**API Errors:**

- 400: Bad Request (validation errors)
- 401: Unauthorized (token expired/invalid)
- 403: Forbidden (unverified email, disabled account, pro feature)
- 404: Not Found
- 500: Server Error

**Business Logic Errors:**

- Email already exists
- Invalid credentials
- Account disabled
- Pro feature access denied

### Step 11.2: Error Display

**User-Friendly Messages:**

- Map technical errors to readable messages
- Show appropriate error dialogs/toasts
- Provide actionable error messages (e.g., "Please verify your email")

**Error Recovery:**

- Retry button for network errors
- Auto-retry with exponential backoff
- Graceful degradation (show cached data if available)

---

## 12. Image Handling

### Step 12.1: Movie Posters

**Image Loading:**

- Use `cached_network_image` package
- Construct full URL: `BASE_URL + poster_path`
- Handle image loading errors (show placeholder)
- Implement image caching

**Image Optimization:**

- Use appropriate image sizes
- Lazy loading for movie lists
- Placeholder images while loading

### Step 12.2: Image URLs

**Poster URL Construction:**

- Base URL: `http://your-server.com/media/`
- Poster path from API: `movies/posters/388361.jpg`
- Full URL: `http://your-server.com/media/movies/posters/388361.jpg`

---

## 13. Testing Strategy

### Step 13.1: Unit Tests

**Test Models:**

- JSON serialization/deserialization
- Model validation

**Test Repositories:**

- Mock API responses
- Test error handling
- Test data transformation

### Step 13.2: Widget Tests

**Test UI Components:**

- Form validation
- Button interactions
- Loading states
- Error states

### Step 13.3: Integration Tests

**Test User Flows:**

- Complete login flow
- Registration and email verification
- Movie browsing and favoriting
- Subscription upgrade

### Step 13.4: API Testing

**Test API Integration:**

- Use mock server or test backend
- Test all endpoints
- Test error scenarios
- Test token refresh flow

---

## 14. Build & Deployment

### Step 14.1: Environment Configuration

**Development:**

- Use local Django server
- Enable debug mode
- Use test payment keys

**Production:**

- Use production API URL
- Disable debug mode
- Use production payment keys
- Configure proper error reporting

### Step 14.2: Android Build

**Configuration:**

- Update `android/app/build.gradle`
- Set up signing config
- Configure ProGuard rules
- Set up app icons and splash screens

**Build APK:**

```bash
flutter build apk --release
```

**Build App Bundle:**

```bash
flutter build appbundle --release
```

### Step 14.3: iOS Build

**Configuration:**

- Update `ios/Runner/Info.plist`
- Configure app icons and splash screens
- Set up signing certificates
- Configure deep linking (URL schemes)

**Build IPA:**

```bash
flutter build ipa --release
```

### Step 14.4: Deep Linking Setup

**Android:**

- Configure intent filters in `AndroidManifest.xml`
- Handle deep links in MainActivity

**iOS:**

- Configure URL schemes in `Info.plist`
- Handle deep links in AppDelegate

---

## 📝 Implementation Checklist

### Phase 1: Setup & Foundation

- [ ] Create Flutter project
- [ ] Add all dependencies
- [ ] Set up project structure
- [ ] Configure API base URL
- [ ] Set up secure storage

### Phase 2: Core Services

- [ ] Create API client with interceptors
- [ ] Implement token management
- [ ] Create all repository classes
- [ ] Set up error handling

### Phase 3: Authentication

- [ ] Create auth models
- [ ] Implement login/register flows
- [ ] Set up email verification deep linking
- [ ] Implement password reset flow
- [ ] Create auth state management

### Phase 4: Movies & Content

- [ ] Create movie models
- [ ] Implement movie repository
- [ ] Create movie list screen
- [ ] Create movie detail screen
- [ ] Implement favorites functionality
- [ ] Implement watch history (pro only)

### Phase 5: Subscription

- [ ] Create subscription models
- [ ] Implement subscription repository
- [ ] Create subscription screen
- [ ] Handle user type restrictions
- [ ] Show upgrade prompts

### Phase 6: UI/UX Polish

- [ ] Design app theme
- [ ] Create reusable widgets
- [ ] Add loading states
- [ ] Add error handling UI
- [ ] Implement pull-to-refresh
- [ ] Add image caching

### Phase 7: Testing & Deployment

- [ ] Write unit tests
- [ ] Write widget tests
- [ ] Test on real devices
- [ ] Configure build for production
- [ ] Deploy to app stores

---

## 🔑 Key Implementation Tips

1. **Start with Authentication:** Get login/register working first, as everything else depends on it.

2. **Use Repository Pattern:** Keeps business logic separate from UI and makes testing easier.

3. **Handle Token Refresh:** Implement automatic token refresh to avoid forcing users to re-login frequently.

4. **User Type Restrictions:** Check user_type before showing pro features. Show upgrade prompts for basic users.

5. **Deep Linking:** Properly configure deep linking for email verification and password reset to work seamlessly.

6. **Image Caching:** Use cached_network_image to improve performance and reduce data usage.

7. **Error Messages:** Always show user-friendly error messages. Don't expose technical details.

8. **Loading States:** Always show loading indicators during API calls to improve UX.

9. **Offline Support:** Consider caching movies locally for offline viewing (advanced feature).

10. **Security:** Never store sensitive data in SharedPreferences. Use flutter_secure_storage for tokens.

---

## 📚 Additional Resources

- Flutter Documentation: https://flutter.dev/docs
- Django REST Framework: https://www.django-rest-framework.org/
- Provider Package: https://pub.dev/packages/provider
- Dio Package: https://pub.dev/packages/dio
- Cached Network Image: https://pub.dev/packages/cached_network_image

---

This guide provides a complete roadmap for building your Flutter mobile app. Follow the phases sequentially, and you'll have a fully functional movie app integrated with your Django REST API!
