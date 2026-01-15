"""
الروابط الرئيسية للتطبيق
"""

from flask import render_template, redirect, url_for, flash, request, jsonify
from flask import send_file, make_response
from flask_login import login_required, current_user
from app import db
from app.models import User, Personnel, Attendance, Leave, Archive
from app.forms import PersonnelForm, AttendanceForm, LeaveForm, SearchForm
from app.utils import export_to_excel, export_to_pdf, backup_database
from datetime import datetime, date
import os
from sqlalchemy import func

def register_routes(app):
    """تسجيل جميع الروابط"""
    
    @app.route('/')
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """لوحة التحكم"""
        # إحصائيات
        stats = {
            'total_personnel': Personnel.query.count(),
            'present_today': Attendance.query.filter_by(
                date=date.today(),
                status='حاضر'
            ).count(),
            'active_leaves': Leave.query.filter_by(status='نشطة').count(),
            'total_attendance': Attendance.query.filter_by(
                date=date.today()
            ).count()
        }
        
        # الإجازات النشطة
        active_leaves = Leave.query.filter_by(status='نشطة')\
            .join(Personnel)\
            .order_by(Leave.end_date)\
            .limit(10)\
            .all()
        
        # آخر التحديثات
        recent_updates = Personnel.query\
            .order_by(Personnel.updated_at.desc())\
            .limit(5)\
            .all()
        
        # الحضور حسب الكتيبة
        attendance_by_battalion = db.session.query(
            Personnel.battalion,
            func.count(Attendance.id).label('count')
        ).join(Attendance)\
         .filter(Attendance.date == date.today())\
         .group_by(Personnel.battalion)\
         .all()
        
        return render_template('dashboard/index.html',
                             stats=stats,
                             active_leaves=active_leaves,
                             recent_updates=recent_updates,
                             attendance_by_battalion=attendance_by_battalion)
    
    @app.route('/personnel')
    @login_required
    def personnel_index():
        """عرض قائمة الأفراد"""
        page = request.args.get('page', 1, type=int)
        per_page = 20
        
        # التصفية
        battalion = request.args.get('battalion', 'all')
        company = request.args.get('company', 'all')
        status = request.args.get('status', 'all')
        
        query = Personnel.query
        
        if battalion != 'all':
            query = query.filter_by(battalion=battalion)
        if company != 'all':
            query = query.filter_by(company=company)
        if status != 'all':
            query = query.filter_by(status=status)
        
        personnel = query.order_by(Personnel.name)\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return render_template('personnel/index.html',
                             personnel=personnel,
                             battalion=battalion,
                             company=company,
                             status=status)
    
    @app.route('/personnel/add', methods=['GET', 'POST'])
    @login_required
    def add_personnel():
        """إضافة فرد جديد"""
        if not current_user.has_permission('add_personnel'):
            flash('ليس لديك صلاحية لإضافة أفراد', 'danger')
            return redirect(url_for('personnel_index'))
        
        form = PersonnelForm()
        
        if form.validate_on_submit():
            # التحقق من عدم تكرار الرقم العسكري
            existing = Personnel.query.filter_by(
                military_number=form.military_number.data
            ).first()
            
            if existing:
                flash('الرقم العسكري موجود مسبقاً', 'danger')
                return redirect(url_for('add_personnel'))
            
            # إنشاء فرد جديد
            personnel = Personnel(
                military_number=form.military_number.data,
                name=form.name.data,
                rank=form.rank.data,
                battalion=form.battalion.data,
                company=form.company.data,
                platoon=form.platoon.data,
                command=form.command.data,
                governorate=form.governorate.data,
                directorate=form.directorate.data,
                village=form.village.data,
                mother_name=form.mother_name.data,
                phone=form.phone.data,
                legal_military_number=form.legal_military_number.data,
                personal_id=form.personal_id.data,
                blood_type=form.blood_type.data,
                qualification=form.qualification.data,
                status=form.status.data,
                join_date=form.join_date.data
            )
            
            # حفظ الصورة
            if form.photo.data:
                filename = save_photo(form.photo.data, personnel.military_number)
                personnel.photo_path = filename
            
            db.session.add(personnel)
            db.session.commit()
            
            # تسجيل في الأرشيف
            archive = Archive(
                module='personnel',
                action='create',
                record_id=personnel.id,
                data_after=personnel.to_dict(),
                user_id=current_user.id
            )
            db.session.add(archive)
            db.session.commit()
            
            flash('تم إضافة الفرد بنجاح', 'success')
            return redirect(url_for('personnel_index'))
        
        return render_template('personnel/add.html', form=form)
    
    @app.route('/personnel/<int:id>')
    @login_required
    def view_personnel(id):
        """عرض بيانات فرد"""
        personnel = Personnel.query.get_or_404(id)
        
        # التحقق من الصلاحية
        if (not current_user.has_permission('view_all') and 
            current_user.unit != personnel.battalion):
            flash('ليس لديك صلاحية لعرض بيانات هذا الفرد', 'danger')
            return redirect(url_for('dashboard'))
        
        # سجل الحضور (آخر 30 يوم)
        attendance = Attendance.query.filter_by(personnel_id=id)\
            .order_by(Attendance.date.desc())\
            .limit(30)\
            .all()
        
        # الإجازات النشطة
        active_leaves = Leave.query.filter_by(
            personnel_id=id,
            status='نشطة'
        ).all()
        
        return render_template('personnel/view.html',
                             personnel=personnel,
                             attendance=attendance,
                             active_leaves=active_leaves)
    
    @app.route('/personnel/<int:id>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_personnel(id):
        """تعديل بيانات فرد"""
        personnel = Personnel.query.get_or_404(id)
        
        # التحقق من الصلاحية
        if not (current_user.has_permission('edit_all') or 
                (current_user.has_permission('edit_own_unit') and 
                 current_user.unit == personnel.battalion)):
            flash('ليس لديك صلاحية لتعديل بيانات هذا الفرد', 'danger')
            return redirect(url_for('view_personnel', id=id))
        
        form = PersonnelForm(obj=personnel)
        
        if form.validate_on_submit():
            # حفظ البيانات القديمة للأرشيف
            old_data = personnel.to_dict()
            
            # تحديث البيانات
            personnel.military_number = form.military_number.data
            personnel.name = form.name.data
            personnel.rank = form.rank.data
            personnel.battalion = form.battalion.data
            personnel.company = form.company.data
            personnel.platoon = form.platoon.data
            personnel.command = form.command.data
            personnel.governorate = form.governorate.data
            personnel.directorate = form.directorate.data
            personnel.village = form.village.data
            personnel.mother_name = form.mother_name.data
            personnel.phone = form.phone.data
            personnel.legal_military_number = form.legal_military_number.data
            personnel.personal_id = form.personal_id.data
            personnel.blood_type = form.blood_type.data
            personnel.qualification = form.qualification.data
            personnel.status = form.status.data
            personnel.join_date = form.join_date.data
            personnel.updated_at = datetime.utcnow()
            
            # تحديث الصورة
            if form.photo.data:
                # حذف الصورة القديمة إذا وجدت
                if personnel.photo_path:
                    delete_photo(personnel.photo_path)
                
                filename = save_photo(form.photo.data, personnel.military_number)
                personnel.photo_path = filename
            
            db.session.commit()
            
            # تسجيل في الأرشيف
            archive = Archive(
                module='personnel',
                action='update',
                record_id=personnel.id,
                data_before=old_data,
                data_after=personnel.to_dict(),
                user_id=current_user.id
            )
            db.session.add(archive)
            db.session.commit()
            
            flash('تم تحديث البيانات بنجاح', 'success')
            return redirect(url_for('view_personnel', id=id))
        
        return render_template('personnel/edit.html', form=form, personnel=personnel)
    
    @app.route('/attendance/daily', methods=['GET', 'POST'])
    @login_required
    def daily_attendance():
        """تسجيل الحضور اليومي"""
        if not current_user.has_permission('attendance'):
            flash('ليس لديك صلاحية لتسجيل الحضور', 'danger')
            return redirect(url_for('dashboard'))
        
        # التاريخ (اليوم افتراضياً)
        date_str = request.args.get('date', date.today().isoformat())
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            selected_date = date.today()
        
        # جلب الأفراد
        personnel_list = Personnel.query.filter_by(status='في الخدمة')\
            .order_by(Personnel.battalion, Personnel.company, Personnel.name)\
            .all()
        
        # جلب الحضور المسجل
        attendance_records = {}
        for record in Attendance.query.filter_by(date=selected_date).all():
            attendance_records[record.personnel_id] = record
        
        if request.method == 'POST':
            # معالجة البيانات المرسلة
            for person in personnel_list:
                status = request.form.get(f'status_{person.id}')
                notes = request.form.get(f'notes_{person.id}', '')
                
                if status:
                    record = attendance_records.get(person.id)
                    
                    if record:
                        # تحديث سجل موجود
                        record.status = status
                        record.notes = notes
                        record.recorded_by = current_user.id
                        record.recorded_at = datetime.utcnow()
                    else:
                        # إنشاء سجل جديد
                        record = Attendance(
                            personnel_id=person.id,
                            date=selected_date,
                            status=status,
                            notes=notes,
                            recorded_by=current_user.id
                        )
                        db.session.add(record)
            
            db.session.commit()
            flash('تم حفظ الحضور بنجاح', 'success')
            return redirect(url_for('daily_attendance', date=selected_date.isoformat()))
        
        return render_template('attendance/daily.html',
                             personnel_list=personnel_list,
                             attendance_records=attendance_records,
                             selected_date=selected_date)
    
    @app.route('/leaves')
    @login_required
    def leaves_index():
        """عرض قائمة الإجازات"""
        page = request.args.get('page', 1, type=int)
        status = request.args.get('status', 'active')
        
        query = Leave.query.join(Personnel)
        
        if status == 'active':
            query = query.filter(Leave.status == 'نشطة')
        elif status == 'ended':
            query = query.filter(Leave.status == 'منتهية')
        
        leaves = query.order_by(Leave.start_date.desc())\
            .paginate(page=page, per_page=20, error_out=False)
        
        return render_template('leaves/index.html', leaves=leaves, status=status)
    
    @app.route('/reports/statistics')
    @login_required
    def statistics_report():
        """تقرير الإحصائيات"""
        if not current_user.has_permission('reports'):
            flash('ليس لديك صلاحية لعرض التقارير', 'danger')
            return redirect(url_for('dashboard'))
        
        # إحصائيات عامة
        stats = {
            'total_by_battalion': db.session.query(
                Personnel.battalion,
                func.count(Personnel.id).label('count')
            ).group_by(Personnel.battalion).all(),
            
            'total_by_rank': db.session.query(
                Personnel.rank,
                func.count(Personnel.id).label('count')
            ).group_by(Personnel.rank).all(),
            
            'attendance_today': db.session.query(
                Attendance.status,
                func.count(Attendance.id).label('count')
            ).filter(Attendance.date == date.today())\
             .group_by(Attendance.status).all(),
            
            'active_leaves_count': Leave.query.filter_by(status='نشطة').count(),
            
            'average_attendance': db.session.query(
                func.avg(
                    func.cast(
                        func.sum(case([(Attendance.status == 'حاضر', 1)], else_=0)),
                        Float
                    )
                ).label('avg')
            ).filter(Attendance.date >= date.today() - timedelta(days=30)).scalar()
        }
        
        return render_template('reports/statistics.html', stats=stats)
    
    @app.route('/export/personnel')
    @login_required
    def export_personnel():
        """تصدير بيانات الأفراد"""
        if not current_user.has_permission('reports'):
            flash('ليس لديك صلاحية للتصدير', 'danger')
            return redirect(url_for('dashboard'))
        
        format = request.args.get('format', 'excel')
        battalion = request.args.get('battalion', 'all')
        
        query = Personnel.query
        
        if battalion != 'all':
            query = query.filter_by(battalion=battalion)
        
        personnel = query.all()
        
        # تحويل إلى قواميس
        data = [p.to_dict() for p in personnel]
        
        if format == 'excel':
            filename = export_to_excel(data, 'personnel')
            return send_file(filename, as_attachment=True)
        elif format == 'pdf':
            filename = export_to_pdf(data, 'قائمة الأفراد')
            return send_file(filename, as_attachment=True)
        
        return redirect(url_for('personnel_index'))
    
    @app.route('/api/search')
    @login_required
    def search_api():
        """واجهة API للبحث"""
        term = request.args.get('q', '')
        limit = request.args.get('limit', 10, type=int)
        
        if not term:
            return jsonify([])
        
        results = Personnel.query.filter(
            (Personnel.name.contains(term)) |
            (Personnel.military_number.contains(term)) |
            (Personnel.personal_id.contains(term))
        ).limit(limit).all()
        
        return jsonify([{
            'id': p.id,
            'name': p.name,
            'military_number': p.military_number,
            'rank': p.rank,
            'battalion': p.battalion
        } for p in results])
    
    @app.route('/api/stats/dashboard')
    @login_required
    def dashboard_stats():
        """إحصائيات لوحة التحكم (JSON)"""
        stats = {
            'total_personnel': Personnel.query.count(),
            'present_today': Attendance.query.filter_by(
                date=date.today(),
                status='حاضر'
            ).count(),
            'active_leaves': Leave.query.filter_by(status='نشطة').count(),
            'attendance_rate': 0
        }
        
        total_today = Attendance.query.filter_by(date=date.today()).count()
        if total_today > 0:
            stats['attendance_rate'] = round(
                (stats['present_today'] / total_today) * 100, 2
            )
        
        return jsonify(stats)
    
    def save_photo(photo_file, military_number):
        """حفظ صورة الفرد"""
        import uuid
        from werkzeug.utils import secure_filename
        
        ext = photo_file.filename.rsplit('.', 1)[1].lower()
        filename = f"{military_number}_{uuid.uuid4().hex[:8]}.{ext}"
        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'],
            'photos',
            filename
        )
        
        photo_file.save(filepath)
        return filename
    
    def delete_photo(filename):
        """حذف صورة"""
        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'],
            'photos',
            filename
        )
        
        if os.path.exists(filepath):
            os.remove(filepath)