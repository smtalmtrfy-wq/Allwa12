 """
نماذج قاعدة البيانات
"""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    """نموذج المستخدم"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(256))
    name = db.Column(db.String(100), nullable=False)
    rank = db.Column(db.String(50))
    unit = db.Column(db.String(100))
    role = db.Column(db.String(20), default='viewer')  # admin, commander, officer, viewer
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # العلاقات
    attendance_records = db.relationship('Attendance', backref='recorder', lazy='dynamic')
    leave_records = db.relationship('Leave', backref='creator', lazy='dynamic')
    
    def set_password(self, password):
        """تشفير كلمة المرور"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """التحقق من كلمة المرور"""
        return check_password_hash(self.password_hash, password)
    
    def has_permission(self, permission):
        """التحقق من صلاحية"""
        from config import Config
        if self.role == 'admin':
            return True
        return permission in Config.PERMISSIONS.get(self.role, [])
    
    def __repr__(self):
        return f'<User {self.username}>'

class Personnel(db.Model):
    """نموذج الأفراد"""
    __tablename__ = 'personnel'
    
    id = db.Column(db.Integer, primary_key=True)
    military_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    rank = db.Column(db.String(50))
    battalion = db.Column(db.String(100))
    company = db.Column(db.String(100))
    platoon = db.Column(db.String(100))
    command = db.Column(db.String(100))
    governorate = db.Column(db.String(100))
    directorate = db.Column(db.String(100))
    village = db.Column(db.String(100))
    mother_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    legal_military_number = db.Column(db.String(20))
    personal_id = db.Column(db.String(20))
    blood_type = db.Column(db.String(10))
    qualification = db.Column(db.String(100))
    photo_path = db.Column(db.String(200))
    status = db.Column(db.String(20), default='في الخدمة')
    join_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    attendance = db.relationship('Attendance', backref='person', lazy='dynamic')
    leaves = db.relationship('Leave', backref='person', lazy='dynamic')
    
    def to_dict(self):
        """تحويل الكائن إلى قاموس"""
        return {
            'id': self.id,
            'military_number': self.military_number,
            'name': self.name,
            'rank': self.rank,
            'battalion': self.battalion,
            'company': self.company,
            'phone': self.phone,
            'status': self.status
        }

class Attendance(db.Model):
    """نموذج الحضور"""
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    personnel_id = db.Column(db.Integer, db.ForeignKey('personnel.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False)  # حاضر، غائب، إجازة، إذن
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('personnel_id', 'date', name='unique_attendance'),)

class Leave(db.Model):
    """نموذج الإجازات"""
    __tablename__ = 'leaves'
    
    id = db.Column(db.Integer, primary_key=True)
    personnel_id = db.Column(db.Integer, db.ForeignKey('personnel.id'), nullable=False)
    leave_type = db.Column(db.String(50))  # سنوية، مرضية، عارضة
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    actual_end_date = db.Column(db.Date)
    days_count = db.Column(db.Integer)
    admin_officer = db.Column(db.String(100))
    status = db.Column(db.String(20), default='نشطة')  # نشطة، منتهية، ملغاة
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # العلاقات
    continuations = db.relationship('LeaveContinuation', backref='leave', lazy='dynamic')

class LeaveContinuation(db.Model):
    """نموذج مواصلة الإجازة"""
    __tablename__ = 'leave_continuation'
    
    id = db.Column(db.Integer, primary_key=True)
    leave_id = db.Column(db.Integer, db.ForeignKey('leaves.id'), nullable=False)
    continuation_date = db.Column(db.Date, nullable=False)
    arrival_date = db.Column(db.Date, nullable=False)
    delay_days = db.Column(db.Integer, default=0)
    delay_reason = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Archive(db.Model):
    """نموذج الأرشيف"""
    __tablename__ = 'archive'
    
    id = db.Column(db.Integer, primary_key=True)
    module = db.Column(db.String(50), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # إنشاء، تحديث، حذف
    record_id = db.Column(db.Integer)
    data_before = db.Column(db.JSON)
    data_after = db.Column(db.JSON)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # العلاقات
    user = db.relationship('User', backref='archive_actions')

@login_manager.user_loader
def load_user(id):
    """تحميل المستخدم لـ Flask-Login"""
    return User.query.get(int(id))