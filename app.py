"""
التطبيق الرئيسي لنظام إدارة اللواء 12 عمالقة - نسخة الويب
"""

from app import create_app, db
from app.models import User, Personnel, Attendance, Leave, LeaveContinuation, Archive
import os

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Personnel': Personnel,
        'Attendance': Attendance,
        'Leave': Leave,
        'LeaveContinuation': LeaveContinuation,
        'Archive': Archive
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # إنشاء الجداول إذا لم تكن موجودة
    app.run(debug=True, host='0.0.0.0', port=5000)