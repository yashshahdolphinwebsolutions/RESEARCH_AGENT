from app.api.routes.auth_routes import auth_bp
from app.api.routes.upload_routes import upload_bp
from app.api.routes.analyze_routes import analyze_bp
from app.api.routes.question_routes import question_bp
from app.api.routes.approval_routes import approval_bp
from app.api.routes.export_routes import export_bp

__all__ = ["auth_bp", "upload_bp", "analyze_bp", "question_bp", "approval_bp", "export_bp"]
