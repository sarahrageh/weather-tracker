#imports

import requests
from datetime import datetime
import sqlite3

#fetch data from API

def extracting():
    base_url="https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude":30.0444,
        "longitude":31.2357,
        "forecast_days":4,
        "timezone":"GMT",
        "daily":["temperature_2m_max","temperature_2m_min","sunrise","sunset"]
    }
    response=requests.get(base_url, params=params)
    return response.json()

#parse & clean the data
    
def transforming(data):
    records=[]
    for i in range(len(list(data["daily"].values())[-1])):
        record={}
        for key, value in data["daily"].items():
            record[key]=value[i]
        records.append(record)

    for record in records:
        record["sunrise"]=(datetime.strptime(record['sunrise'], "%Y-%m-%dT%H:%M")).strftime("%H:%M")
        record["sunset"]=(datetime.strptime(record['sunset'], "%Y-%m-%dT%H:%M")).strftime("%H:%M")
    return records

#save to DB

def loading(records):
    output=None
    with sqlite3.connect("weather.db") as con:
        cur = con.cursor()
        cur.execute("CREATE TABLE if not exists weather_info(time PRIMARY KEY, max, min, sunrise, sunset)")
        for record in records:
            cur.execute("INSERT OR IGNORE INTO weather_info VALUES(?,?,?,?,?)", (record["time"], record["temperature_2m_max"], record["temperature_2m_min"], record["sunrise"], record["sunset"]))
        result=cur.execute("select * from weather_info")
        output=result.fetchall()
    return output

#read & display from DB

def displaying(output):
    for record in output:
        print(f'Date: {record[0]} | Max: {record[1]} | Min: {record[2]} | Sunrise: {record[3]} | Sunset: {record[4]}')

if __name__=="__main__":
    extract=extracting()
    transform=transforming(extract)
    load=loading(transform)
    display=displaying(load)