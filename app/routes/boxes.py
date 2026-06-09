from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.box import BoxDrop
from app.models.request import Request
from app.models.offer import Offer
from datetime import datetime, timezone

boxes_bp = Blueprint("boxes", __name__)

def get_role(user_id, request_obj):
    offer = Offer.query.filter_by(request_id=request_obj.id).first()
    if str(request_obj.user_id) == str(user_id):
        return "requester"
    if offer and str(offer.user_id) == str(user_id):
        return "offerer"
    return None

@boxes_bp.route("/<int:request_id>/drop/", methods=["POST"])
@jwt_required()
def drop_item(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    role = get_role(user_id, r)
    if role != "offerer":
        return jsonify({"error": "Only the offerer can drop the item"}), 403

    data = request.get_json()
    box_location = data.get("box_location")
    if not box_location:
        return jsonify({"error": "Box location is required"}), 400

    existing = BoxDrop.query.filter_by(request_id=request_id).first()
    if existing:
        return jsonify({"error": "Item already dropped"}), 400

    drop = BoxDrop(
        request_id=request_id,
        box_location=box_location,
        dropped_at=datetime.now(timezone.utc)
    )
    db.session.add(drop)
    db.session.commit()

    return jsonify({"message": "Item dropped in box", "box_location": box_location}), 201


@boxes_bp.route("/<int:request_id>/pickup/", methods=["POST"])
@jwt_required()
def pickup_item(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    role = get_role(user_id, r)
    if role != "requester":
        return jsonify({"error": "Only the requester can confirm pickup"}), 403

    drop = BoxDrop.query.filter_by(request_id=request_id).first()
    if not drop:
        return jsonify({"error": "Item has not been dropped yet"}), 400

    drop.picked_up_at = datetime.now(timezone.utc)
    r.status = "fulfilled"
    db.session.commit()

    return jsonify({"message": "Item picked up! Request fulfilled"}), 200


@boxes_bp.route("/<int:request_id>/drop/", methods=["GET"])
@jwt_required()
def get_drop_status(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    role = get_role(user_id, r)
    if not role:
        return jsonify({"error": "Not allowed"}), 403

    drop = BoxDrop.query.filter_by(request_id=request_id).first()
    if not drop:
        return jsonify({"message": "Item not dropped yet"}), 404

    return jsonify({
        "box_location": drop.box_location,
        "dropped_at": drop.dropped_at,
        "picked_up_at": drop.picked_up_at
    }), 200