"""
    Módulo para la lógica del sensor de salida:
    - Revisión del valor del sensor
    - Aplicación de lógica según estado del sensor y otras variables
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""
from datetime import datetime
import traceback

import RPi.GPIO as GPIO

from utils.managers.env_var_manager import GetEnvVarValue

class OutSensorLogic():
    " Clase para manejo de la lógica del sensor de salida "

    def __init__(self, pre, n_pre, motor_mgr, get_env_var):
        self.get_env_var = get_env_var
        self.in_s_pin, self.out_s_pin = (
            GetEnvVarValue.get_presence_sensor_pins()
        )
        self.antibound_sensor = self.get_env_var.get_antibound_sensor()
        self.motor_mgr = motor_mgr
        self.pre = pre
        self.n_pre = n_pre
        self.out_s = self.n_pre
        self.out_s_time = None
        self.out_s_time_sec = 0

    async def check_logic(self, process_state):
        " Función de revisión y aplicación de lógica del sensor de salida "
        try:
            out_s_new = GPIO.input(self.out_s_pin)
            print('out_sensor:', out_s_new)
            if (
                self.out_s == self.n_pre and out_s_new == self.pre and
                process_state == 'active'
            ):
                if self.out_s_time is None:
                    self.out_s_time = datetime.now()
                    self.out_s_time_sec = 0
                else:
                    self.out_s_time_sec = (
                        datetime.now() - self.out_s_time
                    ).total_seconds()
                if self.out_s_time_sec >= self.antibound_sensor:
                    # Desactiva la banda
                    self.motor_mgr.deactive_motor()
                    self.out_s = out_s_new

            if (
                self.out_s == self.pre and out_s_new == self.n_pre and
                process_state == 'active'
            ):
                if self.out_s_time is None:
                    self.out_s_time = datetime.now()
                    self.out_s_time_sec = 0
                else:
                    self.out_s_time_sec = (
                        datetime.now() - self.out_s_time
                    ).total_seconds()
                if self.out_s_time_sec >= self.antibound_sensor:
                    # Activa la banda
                    self.motor_mgr.active_motor()
                    self.out_s = out_s_new
                    self.out_s_time = None
            elif out_s_new == self.n_pre and self.out_s_time is not None:
                self.out_s = out_s_new
                self.out_s_time = None

            if (
                self.out_s == self.pre and out_s_new == self.pre and
                self.out_s_time is not None
            ):
                self.out_s_time = None

        except Exception as error:
            print("Excepcion en revision del sensor salida:", error)
            print('\nTraceback:', traceback.format_exc())
