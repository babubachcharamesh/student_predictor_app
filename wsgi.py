import sys
path = '/home/howtoearnmoneybutwhy/student_predictor_app'  # Replace with your PythonAnywhere path
if path not in sys.path:
    sys.path.append(path)

from app import app as application