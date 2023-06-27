"""
    Módulo para manejo de luces piloto:
    - activación y desactivación de luces piloto
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""

# import time

import RPi.GPIO as GPIO


class PilotLightManager():
    " Clase para manejo de luces piloto "

    def __init__(self, get_env_var):
        self.red_pilot_pin, self.green_pilot_pin = (
            get_env_var.get_pilot_pins()
        )

    def _on(self, light_pin):
        " Activa luz piloto "
        GPIO.output(light_pin, GPIO.HIGH)

    def _off(self, light_pin):
        " Desactiva luz piloto "
        GPIO.output(light_pin, GPIO.LOW)

    def process_activated(self):
        " Aplica acciones en luces piloto al activarse el proceso "
        self._off(self.red_pilot_pin)
        self._on(self.green_pilot_pin)
        print("Apaga luz piloto roja y enciende luz piloto verde ")

    def process_deactivated(self):
        " Aplica acciones en luces piloto al desactivarse el proceso "
        self._off(self.green_pilot_pin)
        self._on(self.red_pilot_pin)
        print("Apaga luz piloto verde y enciende luz piloto roja ")

    # def blink(self, l_pilot_pin, r_pilot_pin):
    #     """
    #         Método que activa luces piloto parpadeando:
    #     """
    #     print(f"Error detectado - Luces piloto parpadeando ")
    #     for i in range(30):
    #         GPIO.setup(l_pilot_pin, GPIO.OUT)
    #         GPIO.setup(r_pilot_pin, GPIO.OUT)
    #         time.sleep(1)
    #         GPIO.setup(l_pilot_pin, GPIO.LOW)
    #         GPIO.setup(r_pilot_pin, GPIO.LOW)
