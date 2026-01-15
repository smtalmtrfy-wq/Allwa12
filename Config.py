"""
إعدادات تطبيق الويب
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """إعدادات أساسية"""
    # السرية
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'لواء-12-عمالقة-2026-سرية-قوية'
    
    # قاعدة البيانات
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+mysqlconnector://root:@localhost/giants_brigade_web'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # تحميل الملفات
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.path.join(basedir, 'static/uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'xlsx'}
    
    # الجلسات
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False  # ضع True للإنتاج مع HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # البريد الإلكتروني (اختياري)
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'smtp.gmail.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS') or True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # إعدادات النظام
    SYSTEM_NAME = "نظام إدارة اللواء 12 عمالقة"
    VERSION = "2.0.0"
    DEVELOPER = "عصمت الحميدي"
    YEAR = 2026
    
    # الوحدات العسكرية
    MILITARY_UNITS = {
        'battalions': ['قيادة اللواء', 'الكتيبة الأولى', 'الكتيبة الثانية', 
                      'الكتيبة الثالثة', 'الكتيبة الرابعة'],
        'companies': ['السرية الأولى', 'السرية الثانية', 
                     'السرية الثالثة', 'السرية الرابعة'],
        'platoons': ['الفصيلة الأولى', 'الفصيلة الثانية', 
                    'الفصيلة الثالثة', 'الفصيلة الرابعة'],
        'ranks': ['جندي', 'عريف', 'رقيب', 'رئيس رقباء', 
                 'ملازم', 'ملازم أول', 'نقيب', 'رائد', 
                 'مقدم', 'عقيد', 'عميد', 'لواء']
    }
    
    # الصلاحيات
    PERMISSIONS = {
        'admin': ['all'],
        'commander': ['view_all', 'edit_own_unit', 'add_personnel', 'reports'],
        'officer': ['view_own_unit', 'edit_limited', 'attendance'],
        'viewer': ['view_only']
    }

class DevelopmentConfig(Config):
    """إعدادات التطوير"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost/giants_dev'

class TestingConfig(Config):
    """إعدادات الاختبار"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

class ProductionConfig(Config):
    """إعدادات الإنتاج"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SESSION_COOKIE_SECURE = True

config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}