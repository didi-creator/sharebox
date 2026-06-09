from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.offer import Offer
from app.models.request import Request

offers_bp = Blueprint("offers", __name__)

@offers_bp.route("/<int:request_id>/offer/", methods=["POST"])
@jwt_required()
def create_offer(request_id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(request_id)

    if r.status != "open":
        return jsonify({"error": "This request is no longer open"}), 400

    if str(r.user_id) == str(user_id):
        return jsonify({"error": "You cannot offer on your own request"}), 400

    existing = Offer.query.filter_by(request_id=request_id).first()
    if existing:
        return jsonify({"error": "Someone already offered for this request"}), 400

    offer = Offer(request_id=request_id, user_id=user_id)
    r.status = "claimed"
    db.session.add(offer)
    db.session.commit()

    return jsonify({"message": "Offer submitted successfully", "offer_id": offer.id}), 201


@offers_bp.route("/<int:request_id>/offer/", methods=["GET"])
@jwt_required()
def get_offer(request_id):
    offer = Offer.query.filter_by(request_id=request_id).first()
    if not offer:
        return jsonify({"message": "No offer yet"}), 404
    return jsonify({
        "offer_id": offer.id,
        "status": offer.status,
        "created_at": offer.created_at
    }), 200