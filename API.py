from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import influxdb_client, os
from influxdb_client import Point
from influxdb_client.client.write_api import SYNCHRONOUS
from influxdb_client.client.exceptions import InfluxDBError
from dotenv import load_dotenv
import threading
import random
import time
import requests
import os
#import board 
#import adafruit_dht // if using a DHT sensor

load_dotenv()

#sensor = adafruit_dht.DHT21(board.D4) // Use this line if using a DHT21 sensor on GPIO pin 4

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY_FLASK')
socketio = SocketIO(app)

token = os.getenv("INFLUXDB_TOKEN")
org = os.getenv("INFLUX_ORG")
url = os.getenv("INFLUXDB_URL")
client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
bucket = os.getenv("INFLUXDB_BUCKET")
write_api = client.write_api(write_options=SYNCHRONOUS)

SERVER_API_URL = os.getenv("SERVER_API_URL")

def read_sensor():
    while True:
        humidity = random.randrange(1, 30, 2) #humidity = sensor.humidity // if using a DHT sensor
        temperature = random.randrange(1, 30, 2) #temperature = sensor.temperature // if using a DHT sensor
        if humidity is not None and temperature is not None:
            try:
                response = requests.post(SERVER_API_URL, json={'temperature': temperature, 'humidity': humidity}) 
                if response.status_code != 200:
                    print('Failed to send data to server:', response.text)
            except Exception as e:
                print('Error sending data:', e)
        time.sleep(5)

@app.route('/', methods=['GET'])
def index():
    return render_template('API.html')

@socketio.on('update_data', namespace='/')
def update_data():
    humidity = random.randrange(1, 30, 2) #humidity = sensor.humidity // if using a DHT sensor
    temperature = random.randrange(1, 30, 2) #temperature = sensor.temperature // if using a DHT sensor
    if humidity is not None and temperature is not None:
        point = (
            Point("measurement1")
                .tag("sensor", "dht")
                .field("field1", temperature)
                .field("field2", humidity)
        )
        try:
            write_api.write(bucket, org, point)
            time.sleep(2)
        except InfluxDBError as e:
            if e.response.status == "401":
                print("No tiene permisos para realizar esta operación")
            if e.response.status == "404":
                print("La base de datos no existe")
        
        emit('data_updated', {'temperature': temperature, 'humidity': humidity})

if __name__ == '__main__':
    sensor_thread = threading.Thread(target=read_sensor)
    sensor_thread.daemon = True
    sensor_thread.start()

    socketio.run(app, host=os.getenv("HOST"), port=os.getenv("PORT"), use_reloader=True, log_output=False)