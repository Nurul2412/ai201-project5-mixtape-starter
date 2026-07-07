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

### Bug 4: I got notified when a friend added my song to a playlist but not when they rated it

- Symptom: A notification was created when a friend added my shared song to a playlist, but no notification was created when a friend rated my shared song.

- How I reproduced the bug: I created a new pytest file named `tests/test_notifications.py`. The test created two users, had one user share a song, then had the other user rate that song. I verified that no notification with the type `song_rated` was created for the song owner. The test failed because the notification was `None`.

- Root cause: The root cause of the bug is in the `rate_song()` function of `services/notification_service.py`. The function successfully created or updated the rating and committed it to the database, but it never called `create_notification()` to notify the original song owner that their song had been rated.

- Files changed: `services/notification_service.py`

- Fix and side effect check: I added a call to `create_notification()` after the rating was saved, ensuring a notification is created whenever someone rates another user's shared song. I also included a check to prevent users from receiving notifications when rating their own songs. After making the change, I reran `pytest tests/test_notifications.py -v`, and the test passed, confirming that rating notifications are now generated correctly while preserving the existing playlist notification behavior.

### Bug 5: Last song in playlist never shows up

- Symptom: The playlist returned one fewer song than expected. When a playlist contained 5 songs, only the first 4 songs were returned, causing the last song to be missing.

- How I reproduce the bug: I ran `pytest tests/test_playlists.py -v`. The tests `test_playlist_returns_all_songs` and `test_playlist_returns_songs_in_order` failed. The expected playlist contained all 5 songs in order, but the returned playlist only contained Tracks 1–4.

- Root cause:  The root cause of the bug is **line 85** in `services/playlist_service.py`:

  ```python
  return [song.to_dict() for song in songs[:-1]]
  ```

  The slice `songs[:-1]` excludes the last element of the list, so the final song in every playlist was omitted before the playlist was returned.

- Files changed: `services/playlist_service.py`

- Fix and side effect check: I changed `songs[:-1]` to `songs`, allowing all songs in the playlist to be returned. After making the change, I reran `pytest tests/test_playlists.py -v`. All three playlist tests passed, confirming that the last song was returned correctly and that the playlist order remained unchanged.

## AI Usage: 

### 1. First I go through the files by myself, then I used chatgpt to better understand what the functions do in each file.

### 2. After reproducing each bug myself using the provided pytest tests, I traced the failing code and identified the suspected root cause independently. I then used ChatGPT to review my reasoning, discuss potential edge cases, and verify that my proposed fix would not introduce regressions. I confirmed each fix by rerunning the relevant pytest tests rather than relying only on the AI's suggestions. I also used ChatGPT to help write a pytest that reproduced Bug #4 by verifying that users receive a notification when another user rates one of their shared songs.