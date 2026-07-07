import pytest
from app import create_app, db
from models import User, Song, Notification
from services.notification_service import rate_song


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


def test_song_owner_gets_notification_when_friend_rates_song(app):
    with app.app_context():
        owner = User(username="owner", email="owner@test.com")
        friend = User(username="friend", email="friend@test.com")
        db.session.add_all([owner, friend])
        db.session.commit()

        song = Song(
            title="Test Song",
            artist="Test Artist",
            genre="rap",
            shared_by=owner.id,
        )
        db.session.add(song)
        db.session.commit()

        rate_song(friend.id, song.id, 5)

        notification = db.session.query(Notification).filter_by(
            user_id=owner.id,
            notification_type="song_rated"
        ).first()

        assert notification is not None
        assert "friend" in notification.body
        assert "Test Song" in notification.body