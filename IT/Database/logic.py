from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, inspect
from sqlalchemy.orm import Session
import pandas as pd
from .model import Student, Teacher, SchoolClass, LiveStudent, Log



#Hoc sinh
def create_student(db: Session, name: str, email: str, password: str):
    student = Student(name=name, email=email, password=password)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

def get_all_students(db: Session):
    return db.query(Student).all()

def get_student_by_email(db: Session, email: str):
    return db.query(Student).filter(Student.email == email).first()

def login_student(db: Session, email: str, password: str) -> bool:
    return db.query(Student).filter(
        Student.email == email,
        Student.password == password
    ).first() is not None

def update_student_data(db: Session, name: str, email: str, password: str):
    student = db.query(Student).filter(Student.email == email).first()
    if student:
        student.name = name
        student.password = password
        db.commit()
        db.refresh(student)
        return True
    return False



# Giao vien
def create_teacher(db: Session, name: str, email: str, password: str):
    teacher = Teacher(name=name, email=email, password=password)
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher

def get_all_teachers(db: Session):
    return db.query(Teacher).all()

def get_teacher_by_email(db: Session, email: str):
    return db.query(Teacher).filter(Teacher.email == email).first()

def login_teacher(db: Session, email: str, password: str) -> bool:
    return db.query(Teacher).filter(
        Teacher.email == email,
        Teacher.password == password
    ).first() is not None




# Lop hoc
def create_class(db: Session, name: str, day: str, time: str):
    class_ = SchoolClass(name=name, day=day, time=time)
    db.add(class_)
    db.commit()
    db.refresh(class_)
    return class_

def get_all_classes(db: Session):
    return db.query(SchoolClass).all()

def get_class_by_day(db: Session, day: str):
    cl = db.query(SchoolClass).filter(SchoolClass.day == day).all()
    if cl:
        cl = [[c.name,c.time] for c in cl]
        return cl
    else:
        return None

def get_class_by_time(db: Session, time: str):
    cl = db.query(SchoolClass).filter(SchoolClass.time == time).all()
    if cl:
        cl = [[c.name,c.day] for c in cl]
        return cl
    else:
        return None

def get_classes_df(db: Session):
    records = db.query(SchoolClass).all()
    if not records:
        return pd.DataFrame()

    data = {}
    for record in records:
        if record.time not in data:
            data[record.time] = {}
        data[record.time][record.day] = record.name

    # Chuyển sang DataFrame
    df = pd.DataFrame.from_dict(data, orient='index')
    df.reset_index(inplace=True)
    df.rename(columns={'index': 'time'}, inplace=True)
    return df.fillna('')

def save_classes_df(db: Session, df: pd.DataFrame):
    db.query(SchoolClass).delete()  # Xoá cũ, lưu mới (hoặc dùng update nếu cần giữ ID)

    for _, row in df.iterrows():
        time = row['time']
        for day, name in row.items():
            if day == 'time':
                continue
            db.add(SchoolClass(time=time, day=day, name=name))
    db.commit()



#Live data
def reset_live_student_data(db: Session,engine):

    inspector = inspect(engine)

    # Nếu bảng đã tồn tại thì xoá đi
    if inspector.has_table("Live_students"):
        LiveStudent.__table__.drop(engine)
        print("Đã xoá bảng Live_students cũ.")

    # Tạo lại bảng
    LiveStudent.__table__.create(engine)
    print("Đã tạo lại bảng Live_students.")

    # Copy dữ liệu từ Student sang LiveStudent
    all_students = db.query(Student).all()
    for s in all_students:
        new_live = LiveStudent(
            name=s.name,
            email=s.email,
            password=s.password,
            role=s.role,
            status1=s.status1,
            status2=s.status2
        )
        db.add(new_live)

    db.commit()
    print(f"Đã sao chép {len(all_students)} học sinh vào bảng Live_students.")


def create_live_student(db: Session, name: str, email: str, password: str):
   live_student = LiveStudent(name=name, email=email, password=password)
   db.add(live_student)
   db.commit()
   db.refresh(live_student)
   return live_student

def get_live_student_by_email(db: Session, email: str):
    return db.query(LiveStudent).filter(LiveStudent.email == email).first()


def get_all_live_students(db: Session):
    return db.query(LiveStudent).all()


#log
def create_log(db: Session, date: str, time: str, email: str, status1: str, status2: str, name: str):
    log = Log(date=date, time=time, email=email, status1=status1, status2=status2, name=name)
    db.add(log)
    db.commit()
    db.refresh(log)

def clear_logs(db: Session):
    db.query(Log).delete()
    db.commit()

def get_logs_by_email(db: Session, email: str):
    return db.query(Log).filter(Log.email == email).all()