from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

import time
import random
import requests

from concurrent import futures

CALLBACK_URL = "http://127.0.0.1:8080/api/debrogliecalculations"

AUTH_TOKEN = "12345678"

executor = futures.ThreadPoolExecutor(max_workers=1)

def calculate_de_broglie_length(calculation_data):
    delay = random.uniform(5, 10)
    time.sleep(delay)
    
    calc_id = calculation_data["id"]
    mass = calculation_data["mass"]
    speed = calculation_data["speed"]

    planck_constant = 6.62607015e-34

    is_success = random.random() < 0.8
    
    if is_success and mass > 0 and speed > 0:
        de_broglie_length = planck_constant / (mass * speed)
    else:
        de_broglie_length = None
    
    return {
        "id": calc_id,
        "de_broglie_length": de_broglie_length,
        "success": is_success,
    }


def calculation_callback(task):
    try:
        result = task.result()
    except futures._base.CancelledError:
        return
    
    calc_id = result["id"]
    nurl = f"{CALLBACK_URL}/{calc_id}/update-length"
    
    if result["success"] and result["de_broglie_length"] is not None:
        answer = {
            "de_broglie_length": result["de_broglie_length"],
            "token": AUTH_TOKEN
        }
    else:
        answer = {
            "rejected": True,
            "token": AUTH_TOKEN
        }
    
    try:
        response = requests.put(nurl, json=answer, timeout=3)
    except requests.RequestException as e:
        print(f"Error sending result to main service: {e}")


@api_view(['POST'])
def calculate_de_broglie_lengths(request):
    if "de_broglie_calculations" not in request.data.keys():
        return Response(
            {"error": "поле de_broglie_calculations обязательно"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    calculations = request.data["de_broglie_calculations"]
    
    if not isinstance(calculations, list):
        return Response(
            {"error": "de_broglie_calculations должен быть списком"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    for calc_data in calculations:
        if "id" in calc_data and "mass" in calc_data and "speed" in calc_data:
            task = executor.submit(calculate_de_broglie_length, calc_data)
            task.add_done_callback(calculation_callback)
    
    return Response(
        {"message": "расчет длины волны де Бройля для частиц начат"},
        status=status.HTTP_200_OK
    )
