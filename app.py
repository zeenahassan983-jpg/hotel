from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import random
import string

app = Flask(__name__)

# إعداد قاعدة البيانات (سيتم إنشاء ملف باسم resort_database.db)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///resort_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# تعريف جدول الحجوزات في قاعدة البيانات
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.String(10), unique=True, nullable=False)
    guest_name = db.Column(db.String(100), nullable=False)
    room_type = db.Column(db.String(50))
    nights = db.Column(db.Integer)
    total_amount = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# إنشاء قاعدة البيانات فعلياً
with app.app_context():
    db.create_all()

def generate_id():
    return 'MUC-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route('/')
def index():
    return render_template('index.html') # تأكد أن ملف الـ HTML اسمه index.html وموجود في فولدر templates

@app.route('/api/reserve', methods=['POST'])
def reserve():
    try:
        data = request.json
        
        # 1. حساب السعر الأساسي (الغرفة * الليالي * العدد)
        base_price = float(data['price']) * int(data['nights']) * int(data['qty'])
        
        # 2. حساب إضافات الإطلالة (View)
        view_extra = 0
        if data['view'] == 'pool': view_extra = 200
        elif data['view'] == 'sea': view_extra = 400
        
        # 3. حساب إضافات الوجبات (Meals) لكل ليلة
        meal_extra = 0
        meal_plan = data['meals']
        if meal_plan == 'breakfast': meal_extra = 100
        elif meal_plan == 'lunch' or meal_plan == 'dinner': meal_extra = 200
        elif meal_plan == 'all': meal_extra = 450
        
        # 4. إضافة منطقة الأطفال
        kids_extra = 150 if data['kidsArea'] else 0
        
        # الإجمالي النهائي
        total = base_price + (view_extra * int(data['nights'])) + (meal_extra * int(data['nights'])) + kids_extra

        # حفظ البيانات في قاعدة البيانات الجديدة
        new_booking_id = generate_id()
        new_entry = Booking(
            booking_id=new_booking_id,
            guest_name=data['name'],
            room_type=data['room'],
            nights=int(data['nights']),
            total_amount=total
        )
        
        db.session.add(new_entry)
        db.session.commit()

        return jsonify({
            "status": "Success",
            "booking_id": new_booking_id,
            "total_amount": total
        })

    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)