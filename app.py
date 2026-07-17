# from flask import Flask, render_template, request, jsonify
# import joblib
# import pandas as pd
# import numpy as np

# app = Flask(__name__) # Variabel ini HARUS bernama 'app' agar Docker/Gunicorn tidak error

# # 1. Load Model dan Encoders
# # Pastikan file .pkl ini ada di folder yang sama
# model = joblib.load('model_random_forest_tidur.pkl')

# # Mapping Manual (Sesuaikan dengan LabelEncoder di Colab)
# mapping_gender = {'Male': 0, 'Female': 1}
# mapping_bmi = {'Normal': 0, 'Overweight': 1, 'Obese': 2, 'Underweight': 3}
# mapping_disorder = {'None': 0, 'Insomnia': 1, 'Sleep Apnea': 2}
# # Untuk Occupation, jika tidak ada di daftar, kita beri nilai default 0 (Student)
# mapping_occ = {'Student': 0, 'Doctor': 1, 'Nurse': 2, 'Engineer': 3, 'Teacher': 4, 'Accountant': 5} 

# @app.route('/')
# def home():
#     return render_template('index.html', prediction_text=None)

# @app.route('/predict', methods=['POST'])
# def predict():
#     try:
#         # Mengambil data dari form HTML
#         gender = request.form.get('gender')
#         age = int(request.form.get('age'))
#         occupation = request.form.get('occupation')
#         sleep_duration = float(request.form.get('sleep_duration'))
#         activity = int(request.form.get('activity'))
#         stress = int(request.form.get('stress'))
#         bmi = request.form.get('bmi')
#         steps = int(request.form.get('steps'))
#         disorder = request.form.get('disorder')
#         caffeine = int(request.form.get('caffeine'))

#         # Handling Opsional (Blood Pressure & Heart Rate)
#         bp = request.form.get('blood_pressure')
#         if not bp: bp = "120/80"
        
#         hr = request.form.get('heart_rate')
#         heart_rate = int(hr) if hr else 72

#         # 2. Proses Encoding Otomatis
#         # Ubah Blood Pressure ke angka sistolik saja seperti tahap preprocessing
#         bp_sys = int(bp.split('/')[0])

#         data_input = {
#             'Gender': mapping_gender.get(gender, 0),
#             'Age': age,
#             'Occupation': mapping_occ.get(occupation, 0),
#             'Sleep Duration': sleep_duration,
#             'Physical Activity Level': activity,
#             'Stress Level': stress,
#             'BMI Category': mapping_bmi.get(bmi, 0),
#             'Blood Pressure': bp_sys,
#             'Heart Rate': heart_rate,
#             'Daily Steps': steps,
#             'Sleep Disorder': mapping_disorder.get(disorder, 0),
#             'Caffeine Consumption': caffeine
#         }

#         # Konversi ke DataFrame dengan urutan kolom yang BENAR
#         fitur_cols = [
#             'Gender', 'Age', 'Occupation', 'Sleep Duration',
#             'Physical Activity Level', 'Stress Level', 'BMI Category',
#             'Blood Pressure', 'Heart Rate', 'Daily Steps', 'Sleep Disorder',
#             'Caffeine Consumption'
#         ]
        
#         df_final = pd.DataFrame([data_input])[fitur_cols]

#         # 3. Prediksi
#         prediction = model.predict(df_final)[0]
        
#         label_map = {0: 'Buruk', 1: 'Cukup', 2: 'Baik'}
#         hasil = label_map[prediction]

#         return render_template('index.html', prediction_text=f'Kualitas Tidur Anda: {hasil}')

#     except Exception as e:
#         return render_template('index.html', prediction_text=f'Error: {str(e)}')

# if __name__ == "__main__":
#     app.run(host='0.0.0.0', port=5000, debug=True)

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__)
app.secret_key = 'kuncirahasiaskripsikamu'

# 1. Load Model (Pastikan file .pkl ini berada di folder yang sama dengan app.py)
model = joblib.load('model_random_forest_tidur.pkl')

# Mapping Manual (Disinkronkan 100% dengan urutan LabelEncoder di Google Colab)
mapping_gender = {'Male': 0, 'Female': 1}
mapping_bmi = {'Normal': 0, 'Overweight': 1, 'Obese': 2, 'Underweight': 3}
mapping_disorder = {'None': 0, 'Insomnia': 1, 'Sleep Apnea': 2}
mapping_occ = {'Student': 0, 'Doctor': 1, 'Nurse': 2, 'Engineer': 3, 'Teacher': 4, 'Accountant': 5} 

@app.route('/')
def home():
    hasil = session.pop('prediction_text', None)
    return render_template('index.html', prediction_text=hasil)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Mengambil data dari form HTML dengan penanganan spasi & huruf kapital (Anti-Meleset)
        gender = request.form.get('gender', '').strip().title()
        age = int(request.form.get('age', 0))
        occupation = request.form.get('occupation', '').strip().title()
        sleep_duration = float(request.form.get('sleep_duration', 0.0))
        activity = int(request.form.get('activity', 0))
        stress = int(request.form.get('stress', 5))
        bmi = request.form.get('bmi', '').strip().title()
        steps = int(request.form.get('steps', 0))
        disorder = request.form.get('disorder', '').strip().title()
        caffeine = int(request.form.get('caffeine', 0))

        # Handling Opsional (Blood Pressure & Heart Rate)
        bp = request.form.get('blood_pressure', '').strip()
        if not bp: 
            bp = "120/80"
        
        hr = request.form.get('heart_rate', '').strip()
        heart_rate = int(hr) if hr else 72

        # Proses ekstraksi angka sistolik dari string Tekanan Darah (Misal: "120/80" -> 120)
        try:
            bp_sys = int(bp.split('/')[0])
        except:
            bp_sys = 120 # Fallback aman jika user salah ketik format

        # Menyusun data ke dalam dictionary dengan fungsi get() aman
        data_input = {
            'Gender': mapping_gender.get(gender, 0),
            'Age': age,
            'Occupation': mapping_occ.get(occupation, 0),
            'Sleep Duration': sleep_duration,
            'Physical Activity Level': activity,
            'Stress Level': stress,
            'BMI Category': mapping_bmi.get(bmi, 0),
            'Blood Pressure': bp_sys,
            'Heart Rate': heart_rate,
            'Daily Steps': steps,
            'Sleep Disorder': mapping_disorder.get(disorder, 0),
            'Caffeine Consumption': caffeine
        }

        # Mengunci urutan kolom agar 100% sama dengan urutan matriks Random Forest saat training
        fitur_cols = [
            'Gender', 'Age', 'Occupation', 'Sleep Duration',
            'Physical Activity Level', 'Stress Level', 'BMI Category',
            'Blood Pressure', 'Heart Rate', 'Daily Steps', 'Sleep Disorder',
            'Caffeine Consumption'
        ]
        
        df_final = pd.DataFrame([data_input])[fitur_cols]

        # 3. Eksekusi Prediksi Model AI
        prediction = model.predict(df_final)[0]

        label_map = {0: 'BAD', 1: 'ENOUGH', 2: 'GOOD'}
        hasil = label_map[prediction]

        from flask import session, redirect, url_for  
        session['prediction_text'] = hasil
        return redirect(url_for('home'))

    except Exception as e:
        return render_template('index.html', prediction_text=f'Error: {str(e)}')

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
