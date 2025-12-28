from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Student(Base):

    __tablename__ = 'students'
    sid = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    email = Column(String(50), unique=True, nullable=False)
    password = Column(String(50), nullable=False)
    role = Column(String(20), default='student')
    status1 = Column(String(20), default='absent')
    status2 = Column(String(20), default='absent')

    def __init__(self, name, email, password, role='student', status1='absent', status2='absent'):
        self.name = name
        self.email = email
        self.password = password
        self.role = role
        self.status1 = status1
        self.status2 = status2

    def __repr__(self):
        return f"<Student(name={self.name}, email={self.email}, role={self.role}, status1={self.status1}, status2={self.status2})>"



class LiveStudent(Base):

    __tablename__ = 'Live_students'
    sid = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    email = Column(String(50), unique=True, nullable=False)
    password = Column(String(50), nullable=False)
    role = Column(String(20), default='student')
    status1 = Column(String(20), default='absent')
    status2 = Column(String(20), default='absent')

    def __init__(self, name, email, password, role='student', status1='absent', status2='absent'):
        self.name = name
        self.email = email
        self.password = password
        self.role = role
        self.status1 = status1
        self.status2 = status2

    def todict(self):
        return {

            'name': self.name,
            'role': self.role,
            'status1': self.status1,
            'status2': self.status2
        }

    def __repr__(self):
        return f"<Live_Student(name={self.name}, email={self.email}, role={self.role}, status1={self.status1}, status2={self.status2})>"



class Teacher(Base):
        __tablename__ = 'teachers'
        tid = Column(Integer, primary_key=True)
        name = Column(String(50), nullable=False)
        email = Column(String(50), unique=True, nullable=False)
        password = Column(String(50), nullable=False)
        role = Column(String(20), default='teacher')
    
        def __init__(self, name, email, password, role='teacher'):
            self.name = name
            self.email = email
            self.password = password
            self.role = role
    
        def __repr__(self):
            return f"<Teacher(name={self.name}, email={self.email}, role={self.role})>"



class SchoolClass(Base):

    __tablename__ = 'classes'
    cid = Column(Integer, primary_key=True)
    day = Column(String(20), nullable=True)
    name = Column(String(50), nullable=True)
    time = Column(String(50), nullable=True)
    status = Column(String(20), default='absent')

    def __init__(self, name, day, time, status='absent'):

        self.name = name
        self.day = day
        self.time = time
        self.status = status

    def __repr__(self):
        return f"<Class(name={self.name}, time={self.time}, status={self.status})>"



class Log(Base):
    __tablename__ = 'logs'
    lid = Column(Integer, primary_key=True)
    date = Column(String(20), nullable=False)
    time = Column(String(20), nullable=False)
    email = Column(String(50), nullable=False)
    status1 = Column(String(20), nullable=True)
    status2 = Column(String(20), nullable=True)
    name = Column(String(50), nullable=True)
    def __init__(self, date, time, email, status1=None, status2=None, name=None):
        self.date = date
        self.time = time
        self.email = email
        self.status1 = status1
        self.status2 = status2
        self.name = name
    def __repr__(self):
        return f"<Log(date={self.date}, time={self.time}, email={self.email}, status1={self.status1}, status2={self.status2}, name={self.name})>"
