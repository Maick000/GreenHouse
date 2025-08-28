from django.shortcuts import render
import influxdb_client, os
from influxdb_client.client.write_api import SYNCHRONOUS
from django.http import JsonResponse
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

token = os.getenv('INFLUXDB_TOKEN')  
org = os.getenv('INFLUXDB_ORG')
url = os.getenv('INFLUXDB_URL')
bucket = os.getenv('INFLUXDB_BUCKET')

client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
write_api = client.write_api(write_options=SYNCHRONOUS)
query_api = client.query_api()

def sensor_data(field):
    query_temp_now = f"""
                        from(bucket: "{bucket}")
                        |> range(start: -10s, stop: now())
                        |> filter(fn: (r) => r["_field"] == "{field}")
                        |> last()
                    """
    resp = query_api.query(query_temp_now, org=org)
    if resp and resp[0].records:
        return resp[0].records[0].get_value()
    else:
        return None

def data_time(field):
    query_temp_now = f"""
                        from(bucket: "{bucket}")
                        |> range(start: -10s, stop: now())
                        |> filter(fn: (r) => r["_field"] == "{field}")
                        |> last()
                    """ 
    resp = query_api.query(query_temp_now, org=org)
    for table in resp:
        for record in table.records:
            if resp and resp[0].records:
                return [resp[0].records[0].get_value(), record["_time"].strftime('%H:%M')]
    else:
        return None

def chart_data(field):
    query_24 = f"""
                from(bucket: "{bucket}")
                |> range(start: -24h)
                |> filter(fn: (r) => r._measurement == "measurement1")
                |> filter(fn: (r) => r._field == "{field}")
                |> window(every: 1h)  // Ajusta el intervalo de tiempo aquí
                |> mean()
                |> yield(name: "mean")
                """
    
    resp = query_api.query(query_24, org=org)
    
    data_list_chart = []
    data_list_table = []

    for table in resp:
        for record in table.records:
            value = record.get_value()
            try:
                time = record["_time"]
            except KeyError:
                time = record["_start"]
            
            time_formatted = time.strftime('%H:%M')
            
            data_point = {"value": value, "time": time_formatted}
            data_list_table.append(data_point)  

            if len(data_list_chart) < 24:
                data_list_chart.append(data_point) 
    
    return {"chart_data": data_list_chart, "table_data": data_list_table}

def register_data(field):
    query_7d = f"""
                    from(bucket: "{bucket}")
                    |> range(start: -6d)
                    |> filter(fn: (r) => r["_field"] == "{field}")
                    |> aggregateWindow(every: 1d, fn: mean)
                    |> group(columns: ["_time"])
                    |> top(n: 1, columns: ["_value"])
                """
    resp = query_api.query(query_7d, org=org)
    
    data_list = []  
    
    for table in resp:
        for record in table.records:
            time_str = record["_time"].strftime('%Y-%m-%d') if isinstance(record["_time"], datetime) else record["_time"]
            data_point = {
                "time": time_str,
                "field": record["_field"],
                "value": record["_value"]
            }
            data_list.append(data_point)
    
    return data_list

def index(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        temp_now = sensor_data("field1")
        hum_now = sensor_data("field2")
        return JsonResponse({'temp_now': temp_now, 'hum_now': hum_now})
    else:
        temp_now = sensor_data("field1")
        hum_now = sensor_data("field2")
        temp_24 = chart_data("field1")
        hum_24 = chart_data("field2")
        
    return render(request, 'index.html', {"temp_now": temp_now, "hum_now": hum_now, "temp_24": temp_24["chart_data"], "hum_24": hum_24["chart_data"], "temp_table": temp_24["table_data"], "hum_table": hum_24["table_data"]})

def history(request):
    date_7d_temp = register_data("field1")
    date_7d_hum = register_data("field2")
    
    return render(request, 'history.html', {"temp_list":date_7d_temp, "hum_list":date_7d_hum})
