from flask import Blueprint, jsonify, session
from models_db.notification import Notification
from services.notification_service import mark_notification_read, mark_all_notifications_read
from services.permission_service import login_required, get_current_user

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")

@notification_bp.route("", methods=["GET"])
@login_required
def get_notifications():
    user = get_current_user()
    notifs = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).limit(50).all()
    unread_count = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    
    return jsonify({
        "success": True,
        "unread_count": unread_count,
        "data": [n.to_dict() for n in notifs]
    }), 200

@notification_bp.route("/<int:notif_id>/read", methods=["PATCH"])
@login_required
def mark_read(notif_id):
    user = get_current_user()
    n = mark_notification_read(notif_id, user.id)
    if not n:
        return jsonify({"success": False, "message": "Notification not found"}), 404
        
    return jsonify({
        "success": True,
        "message": "Notification marked as read",
        "data": n.to_dict()
    }), 200

@notification_bp.route("/read-all", methods=["PATCH"])
@login_required
def mark_all_read():
    user = get_current_user()
    mark_all_notifications_read(user.id)
    return jsonify({
        "success": True,
        "message": "All notifications marked as read"
    }), 200
