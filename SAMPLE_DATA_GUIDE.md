# Sample Data Generation Guide

This project includes a Django management command to automatically generate sample data for all database tables.

## What Gets Generated

The `generate_sample_data` command creates:

### 1. **Users** (5 users)

- admin@example.com (Admin/Superuser)
- john@example.com (Pro user - verified)
- jane@example.com (Basic user - verified)
- bob@example.com (Pro user - unverified)
- alice@example.com (Basic user - verified)

### 2. **Subscription Plans** (5 plans)

- Basic (Monthly - $4.99)
- Standard (Monthly - $9.99)
- Premium (Monthly - $14.99)
- Basic Annual ($49.99)
- Premium Annual ($149.99)

### 3. **Subscriptions & Payments**

- Creates a subscription for each non-admin user
- Links to random subscription plans
- Creates corresponding payment records
- Sets appropriate end dates based on interval

### 4. **Movies** (10 movies)

- Popular films like The Matrix, Inception, Shawshank Redemption, etc.
- Includes YouTube URLs for all movies
- Includes release dates and descriptions

### 5. **Movie Categories** (10 categories)

- Action, Comedy, Drama, Horror, Sci-Fi
- Thriller, Romance, Animation, Documentary, Adventure

### 6. **User-Movie Interactions**

- Each user has 3-7 movies they've interacted with
- Random watched status
- Random favorite status (only for watched movies)
- Random ratings 1-10 (only for watched movies)
- Watched timestamps in the past 30 days

### 7. **OTPs** (for unverified users)

- Generates OTP codes for unverified users
- Sample codes for testing email verification flow

## How to Run

### Prerequisites

1. Make sure your Django project is set up and migrations are applied:

   ```bash
   python manage.py migrate
   ```

2. Ensure your database is configured in `settings.py`

### Generate Sample Data

Run the management command:

```bash
python manage.py generate_sample_data
```

You should see output like:

```
Starting sample data generation...
Creating users...
  ✓ Created user: admin@example.com
  ✓ Created user: john@example.com
  ...
Users: 5 created
Creating subscription plans...
  ✓ Created plan: Basic
  ...
✓ Sample data generated successfully!
```

### Test Login Credentials

After running the command, you can log in with:

| Email             | Password | Type                  |
| ----------------- | -------- | --------------------- |
| admin@example.com | admin123 | Admin (Superuser)     |
| john@example.com  | john123  | Pro User              |
| jane@example.com  | jane123  | Basic User            |
| bob@example.com   | bob123   | Pro User (unverified) |
| alice@example.com | alice123 | Basic User            |

## Accessing Django Admin

To access the Django admin panel:

1. Create a superuser (if not already done):

   ```bash
   python manage.py createsuperuser
   ```

   Or the admin account created by `generate_sample_data` will work:

   - Email: admin@example.com
   - Password: admin123

2. Go to: `http://localhost:8000/admin`

## Important Notes

- **Idempotency**: The command is designed to be idempotent - if you run it multiple times, it won't create duplicates
- **Sample Data Only**: This is for development/testing purposes only
- **No Real Payments**: Subscriptions and payments are simulated (BYPASS_PAYMENT is enabled in settings)
- **YouTube URLs**: All YouTube URLs in sample movies are real and can be watched

## Troubleshooting

### Command not found

Make sure the management command is in the correct location:

```
movie_api/management/commands/generate_sample_data.py
```

### Database connection error

Check your database configuration in `settings.py` - ensure the MySQL server is running and credentials are correct.

### Integrity error / duplicate data

The command checks for existing data before creating, but if you want a fresh start:

1. Delete all records from the database, or
2. Modify the script to remove the existence checks

## Extending the Command

To add more sample data:

1. Add a new method like `create_your_data(self)`
2. Call it from the `handle()` method
3. Follow the same pattern of checking for duplicates before creating

## API Testing

Once sample data is generated, you can test your API endpoints:

```bash
# Get auth token
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"john123"}'

# Get user's subscriptions
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/subscriptions/

# Get movies
curl http://localhost:8000/api/movies/
```
