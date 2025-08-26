import requests
from pymongo import MongoClient
import time

def api_to_mongodb(city):

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=bfac38cf2201c0fad6685f92724b7801&units=metric"

    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()

        client = MongoClient('localhost', 27017)
        weather_db = client['weather_database']
        weather_collection = weather_db['city_weather']

        if data:
            weather_collection.insert_one(data)
            print(f"Weather data for {city} stored in MongoDB")
        else:
            print(f"No data available for {city}")
    else:
        print(f"Failed to fetch data for {city}: {response.status_code}")

moroccan_cities = ["Agadir", "Casablanca", "Marrakech", "Rabat", "Fes", "Tangier"]

for city in moroccan_cities:
    api_to_mongodb(city)
    time.sleep(1)