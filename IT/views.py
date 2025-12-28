"""
Routes and views for the flask application.
type: input type
id: to use call in html code
name: contain data from input
"""

'''
status1: status for morning classes
status2: status for afternoon classes
'''

#Ê có chia ra Blueprint hong má, nhìn đau đầu quá
#Thôi lỡ rồi

import pandas as pd
from calendar import c
from genericpath import exists
import json
from re import L, S
from tkinter import SE, SEL

from requests import Session
from sqlalchemy.util import methods_equivalent

import IT.backend_files.Live_act as live

from IT.Database import db, logic

from geopy.distance import geodesic
from datetime import datetime
from operator import methodcaller
from os import name
from wsgiref.util import request_uri
from flask import jsonify, render_template, session, sessions, url_for, request, redirect, Flask, flash, send_file
from io import BytesIO

from sqlalchemy import create_engine, ForeignKey, Integer, String, Column, DateTime, CHAR
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, scoped_session


from IT import app



app.config['SECRET_KEY'] = 'secret' #viết thí cho rồi

date = live.get_date()
date_data = live.read_datetime()

db.init_db()
cur = db.SessionLocal()
engine = db.engine

cl = logic.get_all_classes(cur)  #Hàm này trả về đối tượng chứa tất cả lớp học

class_day= logic.get_class_by_day(cur, day = date[0]) #Hàm này trả dìa giá trị [ ['tên lớp1,'tg sáng ],#['tên lớp2', 'tg chiều'] ]    


#------------------------------------------------------------------------------------------------------------------------------

#Load trang chu
@app.route('/',methods=['POST','GET'])
@app.route('/home',methods=['POST','GET'])
def home():

    return render_template('home.html')

#Trang dang nhap
@app.route('/loginpage',methods=['POST','GET'])
def loginpage():

    global date_data, date

    if date != date_data:
        
        live.write_datetime()
        logic.reset_live_student_data(cur,engine)
        logic.clear_logs(cur)
        date_data = date


    return render_template('login.html')



@app.route('/logout',methods=['POST','GET'])
def logout():
    session.clear()
    return redirect(url_for('home'))


#Xu ly login chuyen huong tu loginpage sang /login
@app.route('/login', methods=['POST'])
def login():

    global class_day

    session['class1'] = class_day[0]
    session['class2'] = class_day[1]

    data = request.json
    email = data.get('email')
    password = data.get('password')
    longitude = data.get('longitude')
    latitude = data.get('latitude')

    print(f"Longitude: {longitude}, Latitude: {latitude}")

    teacher = logic.get_teacher_by_email(cur, email)
    student = logic.get_student_by_email(cur, email)

    if teacher:
        if teacher.password == password:

            session['email'] = teacher.email
            session['name'] = teacher.name
            session['password'] = teacher.password
            session['role'] = 'teacher'
            session['longitude'] = longitude
            session['latitude'] = latitude

            return jsonify({"success": True, "role": "teacher", "message": "Teacher Login successful"})
        else:
            return jsonify({"success": False, "message": "Something went wrong, try again"}), 401

    elif student:

        if student.password == password:
            session['email'] = student.email
            session['name'] = student.name
            session['password'] = student.password
            session['role'] = 'student'
            session['longitude'] = longitude
            session['latitude'] = latitude

            return jsonify({"success": True, "role": "student", "message": "Student Login successful"})
        else:
            return jsonify({"success": False, "message": "Something went wrong, I don't know :>. Maybe wrong password"}), 401

    else:
        session.clear()
        return jsonify({"success": False, "message": "User not found"}), 401




#Xu ly sign up duoc chuyen huong tu loginpage sang /signup
@app.route('/signup', methods=['POST'])
def signup():

    data = request.json

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    longitude = data.get('longitude')
    latitude = data.get('latitude')
  

    #Check xem nguoi dung co nhap hay khong
    if email == '':
        return jsonify({'sucess': False, 'message': 'Email is required'}), 400
    elif password == '':
        return jsonify({'sucess': True, 'message': 'Password is required'}), 400

    #Kiem tra nguoi dung da dang ky
    if logic.get_student_by_email(cur,email):
        return jsonify({'sucess': False, 'message': 'Email already exists'}), 400

    logic.create_student(cur, name, email, password)
    logic.create_live_student(cur, name, email, password)
    

    return jsonify({'sucess': True, 'message': 'Account created successfully!'}), 201


@app.route('/home_schedule')
def home_schedule():
    a = {'time': '9:00 ~ 11:00'}
    b = {'time': '13:00 ~ 16:00'}
    day = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    mo = logic.get_class_by_time(cur, time = 'morning')
    ev = logic.get_class_by_time(cur, time = 'afternoon')

    for i in mo:
        a[i[1]] = i[0]
    for i in ev:
        b[i[1]] = i[0]

    c = [a,b]

    return render_template('schedule.html', days = day, schedule = c)


#----------------------------------------------TEACHER---------------------------------------------------------




#Teacher dashboard
@app.route('/teacherdashboard',methods=['POST','GET'])
def teacherdashboard():

    if 'email' not in session: return redirect(url_for('loginpage'))

    name = session['name']
    email = session['email']
    role = session['role']
    longitude = session['longitude']
    latitude = session['latitude']

    return render_template('teacher-home.html', name = name, class1 = session['class1'][0], class2 = session['class2'][0])



#List of students (teacher dashboard)
@app.route('/teacherdashboard_history',methods=['POST','GET'])
def teacherdashboard_list():

    if 'email' not in session: return redirect(url_for('loginpage'))
    a = {}
    live_student_data = logic.get_all_live_students(cur)

    for i in live_student_data:
        a[i.email] = i.todict()
    print(a)
    return  render_template('history_teacher.html', data = a)



@app.route('/update_status', methods=['POST'])
def update_status():
    if 'email' not in session or session['role'] != 'teacher':
        return jsonify({'status': 'unauthorized'}), 401

    email = request.form.get('email')
    status1 = request.form.get('status1')
    status2 = request.form.get('status2')

    valid_statuses = ['present', 'presented', 'absent', 'upcoming', 'free']
    if status1 not in valid_statuses or status2 not in valid_statuses:
        flash("Invalid status value!", "error")
        return redirect(url_for('teacherdashboard_list'))

    # Cập nhật LiveStudent trong database
    live_student = logic.get_live_student_by_email(cur, email)

    if live_student:

        live_student.status1 = status1
        live_student.status2 = status2
        cur.commit()

        #Log
        now = datetime.now()
        current_date = str(now.date())
        current_time = now.strftime("%H:%M")
        logic.create_log(cur, current_date, current_time, email, status1, status2, live_student.name)
        cur.commit()
        try:
            cur.commit()
            flash(f"Updated status for {live_student.name} successfully!", "success")
        except Exception as e:
            db.rollback()
            flash("Database error occurred: " + str(e), "error")
    else:
        flash("Student not found!", "error")


    return redirect(url_for('teacherdashboard_list'))


@app.route('/teacherdashboard_schedule',methods = ['POST','GET'])
def teacherdashboard_schedule():

    if 'email' not in session:
        return redirect(url_for('loginpage'))

    df = logic.get_classes_df(cur)
    schedule = df.to_dict(orient='records')
    days = list(df.columns)[1:]

    if request.method == 'POST':
        for i, row in enumerate(schedule):
            for day in days:
                key = f"{i}_{day}"
                value = request.form.get(key)
                if value is not None:
                    row[day] = value
        new_df = pd.DataFrame(schedule)
        logic.save_classes_df(cur, new_df)
        flash("Schedule updated successfully!", "success")
        return redirect(url_for('teacherdashboard_schedule'))

    return render_template('teacher-schedule.html', schedule=schedule, days=days)


@app.route('/export_history',methods =['POST','GET'])
def export_history():

    s_data = logic.get_all_live_students(cur)

    data = [
        {
            'ID': h.sid,
            'Name': h.name,
            'Email': h.email,
            'Morning class': h.status1,
            'Afternoon class': h.status2
        }
        for h in s_data
    ]

    df = pd.DataFrame(data)

    # Xuất ra file CSV trong bộ nhớ
    csv_buffer = BytesIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)

    return send_file(
        csv_buffer,
        mimetype='text/csv',
        download_name='history.csv',
        as_attachment=True
    )

#----------------------------------------------STUDENT---------------------------------------------------------



#Student dashboard
@app.route('/studentdashboard',methods =['POST','GET'])
def studentdashboard():


    if 'email' not in session: return redirect(url_for('/loginpage'))

    name = session['name']
    email = session['email']
    role = session['role']
    latitude = session['latitude']
    longitude = session['longitude']

    # Lưu trạng thái lớp vào session
    classes = [ 
        {'name': session['class1'][0],'time': '9:00 ~ 11:00','status':'absent'}, 
        {'name': session['class2'][0],'time': '13:00 ~ 16:00','status':'absent'}
    ]
    print(classes)

    return render_template('student-home.html', user_name = name, classes = classes)



@app.route('/studentdashboard_ip', methods=['POST'])
def studentdashboard_ip():


    if 'email' not in session:
        return jsonify({'status': 'unauthorized'}), 401


    data = request.get_json()  # Lấy dữ liệu JSON từ body request
    if not data or 'location' not in data:
        return jsonify({'status': 'invalid request'}), 400


    print('-----------lat',session['latitude'])
    print('-----------long',session['longitude'])


    # Lấy file từ file live table
    live_student = logic.get_live_student_by_email(cur,session['email'])


    session['status1'] = live_student.status1
    session['status2'] = live_student.status2

    now = datetime.now().strftime('%H:%M')  # Lấy thời gian hiện tại (giờ và phút)
    time = datetime.strptime(now, "%H:%M").time()


    print(session['status1'])
    print(session['status2'])

    time_9 = datetime.strptime("09:00", "%H:%M").time()
    time_12 = datetime.strptime("11:00", "%H:%M").time()
    time_0 = datetime.strptime("00:00", "%H:%M").time()
    time_13 = datetime.strptime("13:00", "%H:%M").time()
    time_16 = datetime.strptime("15:00", "%H:%M").time()



    #Status 1
    if (session['class1'][0] == '' or session['status1'] == 'free'):
        session['status1'] = 'free'
        live_student.status1 = 'free'

    elif (session['status1'] not in ['presented']):
        if (time_9 <= time <= time_12):
            print('logic status 1 present')
            session['status1'] = 'present'
            live_student.status1 =  'present'

        elif (time_0 <= time <= time_9): 
            session['status1'] = 'upcoming'
            live_student.status1 =  'upcoming'

        elif (session['status1'] == 'present' and time > time_9):
            session['status1'] = 'presented'
            live_student.status1 =  'presented'

        elif (session['status1'] != 'present'):
            session['status1'] = 'absent'
            live_student.status1 = 'absent'



    #Status 2
    if (session['class2'][0] == '' or session['status2'] == 'free'):
        session['status2'] = 'free'
        live_student.status2 = 'free'

    elif (session['status2'] not in 'presented'):
        if (time_13 <= time <= time_16):
            print('logic status 2 present')
            session['status2'] = 'present'
            live_student.status2 = 'present'

        elif (time_0 <= time <= time_13): 
            session['status2'] = 'upcoming'
            live_student.status2 = 'upcoming'

        elif session['status2'] == 'present' and time >= time_16:
            session['status2'] = 'presented'
            live_student.status2 = 'presented'

        elif (session['status2'] != 'present'):
            session['status2'] = 'absent'
            live_student.status2 = 'absent'


    '''
    print(session['status1'])
    print(session['status2'])
    '''

    user_location = {
        'latitude': session['latitude'],
        'longitude': session['longitude']
    }
    class_location = {
        'latitude': 11.106953082137212,  # vĩ độ của lớp
        'longitude': 106.61471803933742  # kinh độ của lớp
    }


    
    if user_location:
            distance = geodesic(
                (user_location['latitude'], user_location['longitude']),
                (class_location['latitude'], class_location['longitude'])
            ).meters
            print('Distance:', distance)
            if distance >= 500 and session['status1'] in ['present']:  # Lấy 500m nha, GPS lệch ói 
                print(session['status1'])
                session['status1'] = 'absent'
                live_student.status1 = 'absent'
                        
            if distance >= 500 and session['status2'] in ['present']:
                session['status2'] = 'absent'
                live_student.status2 = 'absent'
    else:
        session['status1'] = 'err'
        session['status2'] = 'err'
        live_student.status1 = 'err'
        live_student.status2 = 'err'
    

    cur.commit()
    cur.refresh(live_student)

    #Lưu lịch sử

    now = datetime.now()
    date = str(now.date())
    time = now.strftime("%H:%M")
    logic.create_log(cur,date,time,session['email'],session['status1'],session['status2'],session['name'])


    return jsonify({'status1': session['status1'],
                    'status2': session['status2']})




#Info page (Student) dùng để xem thông tin cá nhân và cập nhật thông tin cá nhân, cũng như đổi pass, username đồ đó ha
@app.route('/studentdashboard_profile',methods =['POST','GET'])
def studentdashboard_profile():

    if 'email' not in session: return redirect(url_for('/loginpage'))

    name = session['name']
    email = session['email']
    password = session['password']
    role = session['role']
    longitude = session['longitude']
    latitude = session['latitude']

    if request.method == 'POST':


        student = logic.get_student_by_email(cur, email)
        live_student = logic.get_live_student_by_email(cur, email)
        # Hốt data từ Form xuống
        new_full_name = request.form['full_name']
        new_password = request.form['password']


        if student:

            session['password'] = new_password
            session['name'] = new_full_name

            student.password = new_password
            live_student.password = new_password
            student.name = new_full_name
            live_student.name = new_full_name

        else:

            flash("User not found!", "error")

        flash("Profile updated successfully!", "success")

        cur.commit()

        return redirect(url_for('studentdashboard_profile'))

    return render_template('student-profile.html', full_name = name, email = email, password =  password)



@app.route('/studentdashboard_history', methods = ['POST','GET'])
def studentdashboard_history():

    email = session['email']
    history = logic.get_logs_by_email(cur, email)

    return render_template('attendance-history.html', log = history, email = email)