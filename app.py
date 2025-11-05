from flask import Flask, render_template, request, flash, redirect, url_for
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key'  # For flash messages
MODEL_PATH = 'model.joblib'

@app.route('/', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and (file.filename.endswith('.csv') or file.filename.endswith('.xlsx')):
            try:
                if file.filename.endswith('.csv'):
                    df = pd.read_csv(file)
                else:
                    df = pd.read_excel(file, engine='openpyxl')
                
                # Assume columns: features + 'result'
                required_cols = ['daily_study_hours', 'attendance_percentage', 'family_income', 'high_school_grade', 'num_siblings', 'result']
                if not all(col in df.columns for col in required_cols):
                    flash('Missing required columns in data')
                    return redirect(request.url)
                
                X = df[['daily_study_hours', 'attendance_percentage', 'family_income', 'high_school_grade', 'num_siblings']]
                y = df['result']
                
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                model = RandomForestRegressor(n_estimators=100, random_state=42)
                model.fit(X_train, y_train)
                
                # Evaluate (optional, for logging)
                predictions = model.predict(X_test)
                mse = mean_squared_error(y_test, predictions)
                print(f'Model trained with MSE: {mse}')
                
                joblib.dump(model, MODEL_PATH)
                flash('Model trained successfully!')
                return redirect(url_for('predict'))
            except Exception as e:
                flash(f'Error processing file: {str(e)}')
                return redirect(request.url)
        else:
            flash('Invalid file type. Only CSV/Excel allowed.')
    return render_template('upload.html')

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if not os.path.exists(MODEL_PATH):
        flash('No model trained yet. Upload data first.')
        return redirect(url_for('upload'))
    
    model = joblib.load(MODEL_PATH)
    prediction = None
    
    if request.method == 'POST':
        try:
            data = {
                'daily_study_hours': float(request.form['daily_study_hours']),
                'attendance_percentage': float(request.form['attendance_percentage']),
                'family_income': float(request.form['family_income']),
                'high_school_grade': float(request.form['high_school_grade']),
                'num_siblings': int(request.form['num_siblings'])
            }
            # Basic validation
            if not (0 <= data['attendance_percentage'] <= 100):
                raise ValueError('Attendance must be between 0 and 100')
            if data['daily_study_hours'] < 0:
                raise ValueError('Study hours cannot be negative')
            
            df_input = pd.DataFrame([data])
            prediction = model.predict(df_input)[0]
        except ValueError as ve:
            flash(f'Invalid input: {str(ve)}')
        except Exception as e:
            flash(f'Error: {str(e)}')
    
    return render_template('predict.html', prediction=prediction)

if __name__ == '__main__':
    app.run(debug=True)