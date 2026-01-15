"""
نماذج Flask-WTF للنماذج
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, SelectField, DateField
from wtforms import TextAreaField, BooleanField, IntegerField, FloatField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models import User
import re

class LoginForm(FlaskForm):
    """نموذج تسجيل الدخول"""
    username = StringField('اسم المستخدم', validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('كلمة المرور', validators=[DataRequired()])
    remember_me = BooleanField('تذكرني')
    submit = SubmitField('تسجيل الدخول')

class PersonnelForm(FlaskForm):
    """نموذج إضافة/تعديل فرد"""
    military_number = StringField('الرقم العسكري*', validators=[DataRequired(), Length(1, 20)])
    name = StringField('الاسم*', validators=[DataRequired(), Length(1, 100)])
    rank = SelectField('الرتبة', choices=[('', 'اختر الرتبة')] + [
        ('جندي', 'جندي'), ('عريف', 'عريف'), ('رقيب', 'رقيب'),
        ('رئيس رقباء', 'رئيس رقباء'), ('ملازم', 'ملازم'),
        ('ملازم أول', 'ملازم أول'), ('نقيب', 'نقيب'),
        ('رائد', 'رائد'), ('مقدم', 'مقدم'),
        ('عقيد', 'عقيد'), ('عميد', 'عميد'), ('لواء', 'لواء')
    ])
    battalion = SelectField('الكتيبة', choices=[('', 'اختر الكتيبة')] + [
        ('قيادة اللواء', 'قيادة اللواء'),
        ('الكتيبة الأولى', 'الكتيبة الأولى'),
        ('الكتيبة الثانية', 'الكتيبة الثانية'),
        ('الكتيبة الثالثة', 'الكتيبة الثالثة'),
        ('الكتيبة الرابعة', 'الكتيبة الرابعة')
    ])
    company = SelectField('السرية', choices=[('', 'اختر السرية')] + [
        ('السرية الأولى', 'السرية الأولى'),
        ('السرية الثانية', 'السرية الثانية'),
        ('السرية الثالثة', 'السرية الثالثة'),
        ('السرية الرابعة', 'السرية الرابعة')
    ])
    platoon = SelectField('الفصيلة', choices=[('', 'اختر الفصيلة')] + [
        ('الفصيلة الأولى', 'الفصيلة الأولى'),
        ('الفصيلة الثانية', 'الفصيلة الثانية'),
        ('الفصيلة الثالثة', 'الفصيلة الثالثة'),
        ('الفصيلة الرابعة', 'الفصيلة الرابعة')
    ])
    command = SelectField('القيادة', choices=[('', 'اختر القيادة')] + [
        ('قيادة اللواء', 'قيادة اللواء'),
        ('الكتيبة الأولى', 'الكتيبة الأولى'),
        ('الكتيبة الثانية', 'الكتيبة الثانية'),
        ('الكتيبة الثالثة', 'الكتيبة الثالثة'),
        ('الكتيبة الرابعة', 'الكتيبة الرابعة')
    ])
    governorate = StringField('المحافظة', validators=[Length(0, 100)])
    directorate = StringField('المديرية', validators=[Length(0, 100)])
    village = StringField('القرية', validators=[Length(0, 100)])
    mother_name = StringField('اسم الأم', validators=[Length(0, 100)])
    phone = StringField('رقم الهاتف', validators=[Length(0, 20)])
    legal_military_number = StringField('الرقم العسكري للشرعية', validators=[Length(0, 20)])
    personal_id = StringField('رقم البطاقة الشخصية', validators=[Length(0, 20)])
    blood_type = SelectField('فصيلة الدم', choices=[('', 'اختر فصيلة الدم')] + [
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')
    ])
    qualification = StringField('المؤهل الدراسي', validators=[Length(0, 100)])
    status = SelectField('حالة الخدمة', choices=[
        ('في الخدمة', 'في الخدمة'),
        ('معار', 'معار'),
        ('متقاعد', 'متقاعد'),
        ('مفصول', 'مفصول')
    ], default='في الخدمة')
    join_date = DateField('تاريخ الانضمام', format='%Y-%m-%d')
    photo = FileField('صورة الشخصية', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'الصور فقط!')
    ])
    submit = SubmitField('حفظ')
    
    def validate_phone(self, field):
        """التحقق من صحة رقم الهاتف"""
        if field.data:
            # إزالة جميع المسافات والأقواس
            phone = re.sub(r'\D', '', field.data)
            if not (8 <= len(phone) <= 15):
                raise ValidationError('رقم الهاتف غير صحيح')

class AttendanceForm(FlaskForm):
    """نموذج تسجيل الحضور"""
    date = DateField('التاريخ*', format='%Y-%m-%d', validators=[DataRequired()])
    status = SelectField('الحالة*', validators=[DataRequired()], choices=[
        ('حاضر', 'حاضر'),
        ('غائب', 'غائب'),
        ('إجازة', 'إجازة'),
        ('إذن', 'إذن')
    ])
    notes = TextAreaField('ملاحظات')
    submit = SubmitField('حفظ')

class LeaveForm(FlaskForm):
    """نموذج إضافة إجازة"""
    personnel_id = SelectField('الفرد*', coerce=int, validators=[DataRequired()])
    leave_type = SelectField('نوع الإجازة*', validators=[DataRequired()], choices=[
        ('سنوية', 'سنوية'),
        ('مرضية', 'مرضية'),
        ('عارضة', 'عارضة'),
        ('أخرى', 'أخرى')
    ])
    start_date = DateField('تاريخ البدء*', format='%Y-%m-%d', validators=[DataRequired()])
    end_date = DateField('تاريخ الانتهاء*', format='%Y-%m-%d', validators=[DataRequired()])
    admin_officer = StringField('الضابط المناوب', validators=[Length(0, 100)])
    notes = TextAreaField('ملاحظات')
    submit = SubmitField('حفظ')
    
    def validate(self, extra_validators=None):
        """التحقق من صحة التواريخ"""
        if not super().validate():
            return False
        
        if self.start_date.data and self.end_date.data:
            if self.start_date.data > self.end_date.data:
                self.start_date.errors.append('تاريخ البدء يجب أن يكون قبل تاريخ الانتهاء')
                return False
        
        return True

class LeaveContinuationForm(FlaskForm):
    """نموذج مواصلة الإجازة"""
    leave_id = SelectField('الإجازة*', coerce=int, validators=[DataRequired()])
    continuation_date = DateField('تاريخ المواصلة*', format='%Y-%m-%d', validators=[DataRequired()])
    arrival_date = DateField('تاريخ الوصول*', format='%Y-%m-%d', validators=[DataRequired()])
    delay_reason = TextAreaField('سبب التأخير (إن وجد)')
    submit = SubmitField('حفظ')

class SearchForm(FlaskForm):
    """نموذج البحث"""
    search_type = SelectField('نوع البحث', choices=[
        ('name', 'الاسم'),
        ('military_number', 'الرقم العسكري'),
        ('personal_id', 'رقم البطاقة'),
        ('phone', 'رقم الهاتف')
    ], default='name')
    search_term = StringField('كلمة البحث', validators=[DataRequired()])
    submit = SubmitField('بحث')

class ExportForm(FlaskForm):
    """نموذج التصدير"""
    format = SelectField('الصيغة', choices=[
        ('excel', 'Excel'),
        ('pdf', 'PDF'),
        ('csv', 'CSV')
    ], default='excel')
    start_date = DateField('من تاريخ', format='%Y-%m-%d')
    end_date = DateField('إلى تاريخ', format='%Y-%m-%d')
    battalion = SelectField('الكتيبة', choices=[('all', 'الكل')] + [
        ('قيادة اللواء', 'قيادة اللواء'),
        ('الكتيبة الأولى', 'الكتيبة الأولى'),
        ('الكتيبة الثانية', 'الكتيبة الثانية'),
        ('الكتيبة الثالثة', 'الكتيبة الثالثة'),
        ('الكتيبة الرابعة', 'الكتيبة الرابعة')
    ])
    submit = SubmitField('تصدير')