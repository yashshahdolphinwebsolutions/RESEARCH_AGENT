import os
from flask import Flask
from app.config.config import get_config
from app.extensions import db, jwt, bcrypt, cors, migrate


def create_app(config=None) -> Flask:
    """
    Application factory.
    Usage:
        app = create_app()          # reads FLASK_ENV from environment
        app = create_app(TestingConfig)  # inject custom config for tests
    """
    app = Flask(__name__)

    # ── Load configuration ────────────────────────────────────────
    cfg = config or get_config()
    app.config.from_object(cfg)

    # Ensure upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ── Initialize extensions ─────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["FRONTEND_URL"]}},
        supports_credentials=True,
    )

    # ── Register blueprints ───────────────────────────────────────
    from app.api.routes.auth_routes import auth_bp
    from app.api.routes.upload_routes import upload_bp
    from app.api.routes.analyze_routes import analyze_bp
    from app.api.routes.question_routes import question_bp
    from app.api.routes.approval_routes import approval_bp
    from app.api.routes.export_routes import export_bp

    app.register_blueprint(auth_bp,     url_prefix="/api/auth")
    app.register_blueprint(upload_bp,   url_prefix="/api/upload")
    app.register_blueprint(analyze_bp,  url_prefix="/api/analyze")
    app.register_blueprint(question_bp, url_prefix="/api/questions")
    app.register_blueprint(approval_bp, url_prefix="/api/approval")
    app.register_blueprint(export_bp,   url_prefix="/api/export")

    # ── Register models so Alembic sees them ─────────────────────
    with app.app_context():
        from app.models import user, research_session, generated_question, approval  # noqa

    # ── Register CLI Commands ─────────────────────────────────────
    import click
    @app.cli.command("create-superuser")
    @click.option("--name", prompt="Full Name", help="The name of the superuser.")
    @click.option("--email", prompt="Email Address", help="The email of the superuser.")
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True, help="The password for the superuser.")
    def create_superuser(name, email, password):
        """Create a superuser (admin) user."""
        from app.models.user import User, UserRole
        existing = User.query.filter_by(email=email).first()
        if existing:
            click.echo(f"❌ User with email {email} already exists!")
            return
        
        user = User(
            name=name,
            email=email,
            role=UserRole.ADMIN
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"✅ Superuser '{name}' ({email}) created successfully.")

    return app
