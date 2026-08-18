from datetime import datetime
from extensions import db
from models_db.notification import Notification

def create_notification(user_id, title, message, notification_type, entity_type=None, entity_id=None):
    """
    Creates an in-app notification record for a specific user.
    """
    try:
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            entity_type=entity_type,
            entity_id=entity_id
        )
        db.session.add(notif)
        db.session.commit()
        return notif
    except Exception:
        db.session.rollback()
        return None

def mark_notification_read(notification_id, user_id):
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if notif and not notif.is_read:
        notif.is_read = True
        notif.read_at = datetime.utcnow()
        db.session.commit()
    return notif

def mark_all_notifications_read(user_id):
    Notification.query.filter_by(user_id=user_id, is_read=False).update({
        Notification.is_read: True,
        Notification.read_at: datetime.utcnow()
    })
    db.session.commit()
