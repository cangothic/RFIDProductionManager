"""
    Módulo para manejor del motor de la banda:
    - Activación y desactivación del motor de la banda
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""
import RPi.GPIO as GPIO


class MotorDriverManager():
    " Clase para manejo del driver del motor de banda "

    def __init__(self, get_env_var):
        self.motor_driver_pin = get_env_var.get_motor_driver_pin()

    def active_motor(self):
        " Activa el motor de la banda "
        GPIO.output(self.motor_driver_pin, GPIO.HIGH)
        print("--- Se activa motor de banda ---")

    def deactive_motor(self):
        " Desactiva el motor de la banda "
        GPIO.output(self.motor_driver_pin, GPIO.LOW)
        print("--- Se desactiva motor de banda ---")
