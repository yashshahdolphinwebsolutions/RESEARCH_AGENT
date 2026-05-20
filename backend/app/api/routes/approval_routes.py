from flask import Blueprint, request
from app.api.controllers.approval_controller import ApprovalController

approval_bp = Blueprint("approval", __name__)
controller = ApprovalController()


@approval_bp.post("/")
def create_approval():
    """POST /api/approval — Create a new approval request for a session."""
    data = request.get_json(force=True)
    return controller.create_approval(data)


@approval_bp.get("/pending")
def list_pending():
    """GET /api/approval/pending — List all pending approvals (reviewer/admin only)."""
    return controller.list_pending()


@approval_bp.get("/history")
def list_history():
    """GET /api/approval/history — List all resolved (approved/rejected) approvals."""
    return controller.list_history()


@approval_bp.get("/<int:approval_id>")
def get_approval(approval_id: int):
    """GET /api/approval/<id> — Get approval detail with full session analysis."""
    return controller.get_approval_detail(approval_id)


@approval_bp.post("/<int:approval_id>/approve")
def approve(approval_id: int):
    """POST /api/approval/<id>/approve — Approve a pending workflow."""
    data = request.get_json(force=True)
    return controller.approve(approval_id, data)


@approval_bp.post("/<int:approval_id>/reject")
def reject(approval_id: int):
    """POST /api/approval/<id>/reject — Reject a pending workflow."""
    data = request.get_json(force=True)
    return controller.reject(approval_id, data)
