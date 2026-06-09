from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.request import Request

requests_bp = Blueprint("requests", __name__)

@requests_bp.route("/", methods=["GET"])
def get_requests():
    category = request.args.get("category")
    query = Request.query.filter_by(status="open")
    if category:
        query = query.filter_by(category=category)
    items = query.order_by(Request.created_at.desc()).all()
    return jsonify([{
        "id": r.id,
        "title": r.title,
        "description": r.description,
        "category": r.category,
        "status": r.status,
        "created_at": r.created_at
    } for r in items]), 200

@requests_bp.route("/", methods=["POST"])
@jwt_required()
def create_request():
    user_id = get_jwt_identity()
    data = request.get_json()
    title = data.get("title")
    if not title:
        return jsonify({"error": "Title is required"}), 400
    new_request = Request(
        title=title,
        description=data.get("description"),
        category=data.get("category"),
        user_id=user_id
    )
    db.session.add(new_request)
    db.session.commit()
    return jsonify({"message": "Request created", "id": new_request.id}), 201

@requests_bp.route("/<int:id>/", methods=["GET"])
def get_one_request(id):
    r = Request.query.get_or_404(id)
    return jsonify({
        "id": r.id,
        "title": r.title,
        "description": r.description,
        "category": r.category,
        "status": r.status,
        "created_at": r.created_at
    }), 200

@requests_bp.route("/<int:id>/", methods=["DELETE"])
@jwt_required()
def delete_request(id):
    user_id = get_jwt_identity()
    r = Request.query.get_or_404(id)
    if str(r.user_id) != str(user_id):
        return jsonify({"error": "Not allowed"}), 403
    db.session.delete(r)
    db.session.commit()
    return jsonify({"message": "Request deleted"}), 200
