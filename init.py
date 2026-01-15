"""
تهيئة تطبيق Flask
"""

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from config import config
import os

# إنشاء كائنات الامتدادات
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()

def create_app(config_name='default'):
    """دالة إنشاء التطبيق"""
    app = Flask(__name__)
    
    # تحميل الإعدادات
    app.config.from_object(config[config_name])
    
    # تهيئة الامتدادات
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    
    # إعداد Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'
    login_manager.login_message_category = 'warning'
    
    # إنشاء مجلدات التحميل
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'photos'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'documents'), exist_ok=True)
    
    # تسجيل النماذج (Blueprints)
    from .auth import auth as auth_blueprint
    from .main import main as main_blueprint
    from .personnel import personnel as personnel_blueprint
    from .attendance import attendance as attendance_blueprint
    from .leaves import leaves as leaves_blueprint
    from .reports import reports as reports_blueprint
    
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    app.register_blueprint(personnel_blueprint, url_prefix='/personnel')
    app.register_blueprint(attendance_blueprint, url_prefix='/attendance')
    app.register_blueprint(leaves_blueprint, url_prefix='/leaves')
    app.register_blueprint(reports_blueprint, url_prefix='/reports')
    app.register_blueprint(main_blueprint)
    
    # معالجة الأخطاء
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(500)
    def internal_error(e):
        return render_template('errors/500.html'), 500
    
    return app