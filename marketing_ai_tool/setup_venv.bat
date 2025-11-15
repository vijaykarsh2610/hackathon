@echo off
echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing requirements...
pip install -r requirements.txt

echo Setup complete! Virtual environment is ready.
echo To activate later, run: venv\Scripts\activate
echo To run the app: streamlit run app.py
pause