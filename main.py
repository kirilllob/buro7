import json
import requests
from geopy import distance
import folium
from flask import Flask
import os
from dotenv import load_dotenv


def get_stations():
    with open('charging_stations_by.json', 'r',encoding="utf-8") as file:
        charging_stations = json.load(file)
    return charging_stations


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    if not geo_objects:
        return None
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def create_map(coordinates,sorted_stations_info):
    m = folium.Map(location=coordinates)
    for sorted_station_info in sorted_stations_info:
        folium.Marker(
            location=[sorted_station_info["latitude"], sorted_station_info["longitude"]],
            tooltip="Click me!",
            popup="begthyrntmu",
            icon=folium.Icon(color="green"),
        ).add_to(m)
        m.save("index.html")


def read_map():
    with open('index.html') as file:
        return file.read()
    

def main():
    load_dotenv()
    apikey = os.getenv("APIKEY")
    address = input("Где вы сейчас находитесь: ")
    stations = get_stations()
    coordinates = get_coordinates(apikey, address)
    all_station_info = []
    for station in stations:
        station_name = station["name"]
        station_longitude = station["longitude"]
        station_latitude = station["latitude"]
        station_cordinates = station_latitude,station_longitude
        station_distance = distance.distance(coordinates,station_cordinates).km
        station_info = {
            "title":station_name,
            "distance":station_distance,
            "latitude":station_latitude,
            "longitude":station_longitude,
        }
        all_station_info.append(station_info)
    sorted_stations_info = sorted(all_station_info, key=lambda x: x["distance"])[:15]
    create_map(coordinates,sorted_stations_info)
    app = Flask("index.html")
    app.add_url_rule('/', 'station_map', read_map)
    app.run('0.0.0.0')


if __name__=="__main__":
    main()