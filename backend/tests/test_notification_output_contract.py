from datetime import datetime, timezone
import uuid

from app.schemas.domain import NotificationOut

def test_notification_output_preserves_unread_state():
    item = NotificationOut(id=uuid.uuid4(), title='Diagnosis ready', body='Your crop scan is ready.', category='diagnosis', is_read=False, created_at=datetime.now(timezone.utc))
    assert item.is_read is False
    assert item.link is None

def test_notification_output_accepts_internal_navigation_link():
    item = NotificationOut(id=uuid.uuid4(), title='Consultation', body='An expert replied.', category='consultation', is_read=True, link='/consultations/123', created_at=datetime.now(timezone.utc))
    assert item.link == '/consultations/123'
