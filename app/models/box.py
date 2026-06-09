from app import db

class BoxDrop(db.Model):
    __tablename__ = "box_drops"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("requests.id"), nullable=False)
    box_location = db.Column(db.String(100), nullable=False)
    dropped_at = db.Column(db.DateTime)
    picked_up_at = db.Column(db.DateTime)