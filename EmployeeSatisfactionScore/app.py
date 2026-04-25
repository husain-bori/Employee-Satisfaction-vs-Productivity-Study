
import pickle
from pathlib import Path
from flask import Flask, render_template, flash, request
from flask_wtf import FlaskForm
from wtforms import SelectField, IntegerField, FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange, InputRequired

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))
app.config['SECRET_KEY'] = '$$$FLSK'
app.config['WTF_CSRF_ENABLED'] = False

# Load model and vectorizer
with open(BASE_DIR / 'artifacts' / 'model.bin', 'rb') as f:
    model = pickle.load(f)

with open(BASE_DIR / 'artifacts' / 'vectorizer.bin', 'rb') as f:
    dv = pickle.load(f)


class EmployeeForm(FlaskForm):
    department = SelectField('Department', choices=[
        ('IT','IT'), ('HR','HR'), ('Finance','Finance'),
        ('Operations','Operations'), ('Sales','Sales'),
        ('Customer Support','Customer Support'),
        ('Engineering','Engineering'), ('Marketing','Marketing'), ('Legal','Legal')
    ], validators=[DataRequired()])

    gender = SelectField('Gender', choices=[
        ('Male','Male'), ('Female','Female'), ('Other','Other')
    ], validators=[DataRequired()])

    age = IntegerField('Age', validators=[InputRequired(), NumberRange(min=18, max=70)])

    job_title = SelectField('Job Title', choices=[
        ('Specialist','Specialist'), ('Developer','Developer'),
        ('Analyst','Analyst'), ('Manager','Manager'),
        ('Technician','Technician'), ('Engineer','Engineer'),
        ('Consultant','Consultant')
    ], validators=[DataRequired()])

    years_at_company = IntegerField('Years at Company', validators=[InputRequired()])

    education_level = SelectField('Education Level', choices=[
        ('High School','High School'),
        ('Bachelor',"Bachelor's Degree"),
        ('Master',"Master's Degree"),
        ('PhD',"Doctorate")
    ], validators=[DataRequired()])

    performance_score = IntegerField('Performance Score', validators=[
        InputRequired(), NumberRange(min=1, max=10)
    ])

    monthly_salary = FloatField('Monthly Salary', validators=[InputRequired()])
    work_hours_per_week = IntegerField('Work Hours per Week', validators=[InputRequired()])
    projects_handled = IntegerField('Projects Handled', validators=[InputRequired()])
    overtime_hours = IntegerField('Overtime Hours', validators=[InputRequired()])
    sick_days = IntegerField('Sick Days', validators=[InputRequired()])
    remote_work_frequency = IntegerField('Remote Work Frequency', validators=[InputRequired()])
    team_size = IntegerField('Team Size', validators=[InputRequired()])
    training_hours = IntegerField('Training Hours', validators=[InputRequired()])
    promotions = IntegerField('Promotions', validators=[InputRequired()])

    submit = SubmitField('Predict Satisfaction Score')


@app.route('/', methods=['GET', 'POST'])
def home():
    form = EmployeeForm()

    if form.validate_on_submit():
        # Collect input data
        data = {
            'Department': form.department.data,
            'Gender': form.gender.data,
            'Age': form.age.data,
            'Job_Title': form.job_title.data,
            'Years_At_Company': form.years_at_company.data,
            'Education_Level': form.education_level.data,
            'Performance_Score': form.performance_score.data,
            'Monthly_Salary': form.monthly_salary.data,
            'Work_Hours_Per_Week': form.work_hours_per_week.data,
            'Projects_Handled': form.projects_handled.data,
            'Overtime_Hours': form.overtime_hours.data,
            'Sick_Days': form.sick_days.data,
            'Remote_Work_Frequency': form.remote_work_frequency.data,
            'Team_Size': form.team_size.data,
            'Training_Hours': form.training_hours.data,
            'Promotions': form.promotions.data
        }

        # Transform input
        data_transformed = dv.transform([data])

        # Predict
        score = model.predict(data_transformed)[0]

        # Show result
        return render_template(
            'result.html',
            satisfaction_score=round(score, 2),
            satisfaction_icon="😊",
            satisfaction_message="Content with the job!"
        )

    return render_template('index.html', form=form)


if __name__ == '__main__':
    app.run()
