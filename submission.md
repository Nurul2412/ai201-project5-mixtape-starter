# Mixtape Bug Hunt Submission

## Codebase Map

### Main Files

- `app.py`: Creates the Flask app, configures SQLAlchemy, sets app settings, registers the `songs`, `playlists`, `users`, and `feed` blueprints, and initializes the database.
- `models.py`: Defines the database models for users, songs, playlists, ratings, listening events, notifications, and tags. It also defines association tables for friendships, song tags, and playlist entries.
- `seed_data.py`: Resets and populates the database with sample users, friendships, songs, tags, playlists, listening events, streak data, and notifications. This data is used to reproduce and test the bugs.

### Routes

- `routes/songs.py`: Handles song search, getting song details, rating songs, and recording listening events.
- `routes/playlists.py`: Handles playlist creation, getting playlist details, getting playlist songs, and adding songs to playlists.
- `routes/users.py`: Handles user profiles, listening streaks, notifications, and marking notifications as read.
- `routes/feed.py`: Handles the Friends Listening Now feed and user activity feed.

### Services

- `services/search_service.py`: Contains the song search logic.
- `services/playlist_service.py`: Contains playlist creation, lookup, and playlist song retrieval logic.
- `services/streak_service.py`: Contains listening streak logic and listening event recording.
- `services/feed_service.py`: Contains logic for the Friends Listening Now feed and activity feed.
- `services/notification_service.py`: Contains logic for rating songs, playlist notifications, retrieving notifications, and marking notifications as read.

## Architecture Pattern

The app follows this general flow:

Client request → Route → Service → Model/Database → JSON response

The route files handle HTTP requests and responses. The service files contain the main business logic. The model file defines how data is stored in the database.

## Data Flow Example: Viewing Playlist Songs

1. A client sends a `GET` request to `/playlists/<playlist_id>/songs`.
2. `routes/playlists.py` receives the request in the `get_songs()` route.
3. The route calls `get_playlist_songs(playlist_id)` from `services/playlist_service.py`.
4. The service looks up the playlist and retrieves its songs from the database.
5. The service returns the playlist songs.
6. The route returns the songs as JSON with a count.

## Bug Fixes

### Bug 1: listening streak keeps resetting

- Symptom:  The listening streak resets instead of incrementing when a user listens on Saturday and then Sunday.

- How I reproduced it:

  I ran:

  `pytest tests/test_streaks.py -v`

  The first four tests passed, but `test_streak_increments_on_sunday` failed. The expected streak was 2 after listening on Saturday and Sunday, but the actual streak was 1, confirming the bug before making any code changes.

- Root cause: The root cause of the bug is **line 73** in `services/streak_service.py`:

  ```python
  elif days_since_last == 1 and today.weekday() != 6:
      user.listening_streak += 1
```

The consecutive-day check incorrectly excluded Sundays by requiring today.weekday() != 6. As a result, a Saturday-to-Sunday listening streak was treated as a reset instead of a continuation.

- Files changed: services/streak_service.py

- Fix and side effect check: I removed "and today.weekday() != 6" on line 73 of services/streak_service.py which got rid of the bug.

This allows the streak to increment on any consecutive day, including Saturday to Sunday.

After making the change, I reran:

`pytest tests/test_streaks.py -v`

All five streak tests passed, confirming that the Sunday bug was fixed while the existing streak behavior for new users, consecutive days, same-day listens, and skipped days continued to work correctly.

### Bug 2: 

- Symptom:
- Root cause:
- Files changed:
- Fix:
- How I tested:

### Bug 3: 

- Symptom:
- Root cause:
- Files changed:
- Fix:
- How I tested: