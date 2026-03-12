import json

def cargar_camaras():

    with open("cameras.json","r") as f:
        data = json.load(f)

    return data["cameras"]