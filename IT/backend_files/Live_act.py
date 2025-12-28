import pandas as pd
import datetime
from pandas import DataFrame as df

def get_date():
    x = datetime.datetime.now()
    date = datetime.datetime.now().strftime('%A')
    day = datetime.datetime.now().strftime('%d')
    month = datetime.datetime.now().strftime('%m')
    year = datetime.datetime.now().strftime('%Y')
    return [date,day,month,year]

def write_datetime():
    try:

        file = open('IT/current_activities/Datetime.txt','w',encoding = 'utf-8')
        for i in get_date():
            file.write(i + '\n')

    finally:
        file.close()

def read_datetime():
    try:
        file = open('IT/current_activities/Datetime.txt','r',encoding = 'utf-8')
        lines = file.readlines()
        lines = [line.strip() for line in lines]
        return lines
    finally:
        file.close()