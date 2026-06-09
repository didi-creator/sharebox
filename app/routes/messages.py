from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.message import Message
from app.models.request import Request
from app.models.offer import Offer

messages_bp = Blueprint("messages", __name__)

def get_role(user_id, request_obj):
    offer = Offer.query.filter_by(request_id=request_obj.id).first()
    if str(request_obj.user_id) == str(user_id):
        return "requester"
    if offer and str(offer.user_id) == str(user_id):
        return "offerer"
    return None

@messages_bp.route("/<int:request_id>/messages/", methods=["GET"])
@jwt_required()
def get_messages(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    role = get_role(user_id, r)
    if not role:
        return jsonify({"error": "Not allowed"}), 403

    msgs = Message.query.filter_by(request_id=request_id).order_by(Message.created_at).all()
    return jsonify([{
        "id": m.id,
        "sender_role": m.sender_role,
        "content": m.content,
        "created_at": m.created_at
    } for m in msgs]), 200


@messages_bp.route("/<int:request_id>/messages/", methods=["POST"])
@jwt_required()
def send_message(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    role = get_role(user_id, r)
    if not role:
        return jsonify({"error": "Not allowed"}), 403

    data = request.get_json()
    content = data.get("content")
    if not content:
        return jsonify({"error": "Message cannot be empty"}), 400

    msg = Message(request_id=request_id, sender_role=role, content=content)
    db.session.add(msg)
    db.session.commit()

    return jsonify({"message": "Message sent", "sender_role": role}), 201