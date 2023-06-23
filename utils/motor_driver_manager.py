"""
    Módulo para manejor del motor de la banda:
    - Activación y desactivación del motor de la banda
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""
import RPi.GPIO as GPIO

from utils.env_var_manager import GetEnvVarValue

class MotorDriverManager():
    " Clase para manejo del driver del motor de banda "

    def __init__(self):
        self.motor_driver_pin = GetEnvVarValue.get_motor_pin()

    def active_motor(self):
        " Activa el motor de la banda "
        GPIO.output(self.motor_driver_pin, GPIO.HIGH)
        print(f"--- Se activa motor de banda ---")
    
    def deactive_motor(self):
        " Desactiva el motor de la banda "
        GPIO.output(self.motor_driver_pin, GPIO.LOW)
        print(f"--- Se desactiva motor de banda ---")
