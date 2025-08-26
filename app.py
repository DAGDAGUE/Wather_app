import matplotlib
matplotlib.use('Agg') 

from flask import Flask, render_template
from pymongo import MongoClient
import base64
import matplotlib.pyplot as plt
from io import BytesIO
from pymongo import DESCENDING

app = Flask(__name__)

client = MongoClient('localhost', 27017)
db = client['weather_db']
collection = db['weather_data']


@app.route('/')
def cities():
    cities = collection.distinct('name')
    return render_template('cities.html', cities=cities)


@app.route('/cities/<city_name>')
def city_info(city_name):
    weather_chart = collection.find({'name': city_name}).sort('_id', DESCENDING).limit(10)
    weather_table_records = collection.find({'name': city_name}, {'main.temp': 1, 'main.humidity': 1}, sort=[('_id', -1)])

    temperatures = []
    humidities = []

    weather_data_table = []
    for record in weather_table_records:
        if 'main' in record:
            temp = record['main']['temp'] if 'temp' in record['main'] else None
            humidity = record['main']['humidity'] if 'humidity' in record['main'] else None
            weather_data_table.append({'temperature': temp, 'humidity': humidity})

    for record in weather_chart:
        if 'main' in record:
            if 'temp' in record['main']:
                temperatures.append(record['main']['temp'])
            if 'humidity' in record['main']:
                humidities.append(record['main']['humidity'])

    temp_chart_img = generate_temperature_chart(temperatures) if temperatures else None
    humidity_chart_img = generate_humidity_chart(humidities) if humidities else None

    weather_data = collection.find_one({'name': city_name}, sort=[('_id', -1)])

    return render_template('city_info.html', weather=weather_data, temp_chart_img=temp_chart_img, weather_data_table=weather_data_table, humidity_chart_img=humidity_chart_img)

def generate_temperature_chart(temperatures):
    if temperatures:
        plt.figure(figsize=(8, 6))
        plt.bar(range(1, len(temperatures) + 1), temperatures, color='red')
        plt.xlabel('Sequence')
        plt.ylabel('Temperature (°C)')
        plt.title('Temperature Forecast')
        plt.grid(True)

        buffer = BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        chart_image = base64.b64encode(buffer.getvalue()).decode('utf-8')
        plt.close()

        return chart_image
    else:
        return None


def generate_humidity_chart(humidities):
    if humidities:
        plt.figure(figsize=(8, 6))
        plt.bar(range(1, len(humidities) + 1), humidities, color='blue')
        plt.xlabel('Sequence')
        plt.ylabel('Humidity (%)')
        plt.title('Humidity Forecast')
        plt.grid(True)

        buffer = BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        chart_image = base64.b64encode(buffer.getvalue()).decode('utf-8')
        plt.close()

        return chart_image
    else:
        return None


if __name__ == '__main__':
    app.run(debug=True)
