"""
    Módulo para la lógica del sensor de entrada:
    - Revisión del valor del sensor
    - Aplicación de lógica según estado del sensor y otras variables
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""
from datetime import datetime
import traceback

import RPi.GPIO as GPIO

from utils.managers.pilot_light_manager import PilotLightManager
from utils.managers.dmx_light_manager import DmxLightManager

class InSensorLogic():
    " Clase para manejo de la lógica del sensor de entrada "

    def __init__(self, pre, n_pre, send_msg_mgr, motor_mgr, get_env_var):
        self.in_s_pin, self.out_s_pin = (
            get_env_var.get_presence_sensor_pins()
        )
        self.antibound_sensor = get_env_var.get_antibound_sensor()
        self.deactive_time = get_env_var.get_deactive_time()
        self.send_msg_mgr = send_msg_mgr
        self.motor_mgr = motor_mgr
        self.pilot_mgr = PilotLightManager(get_env_var)
        self.dmx_mgr = DmxLightManager()
        self.pre = pre
        self.n_pre = n_pre
        self.in_s = self.n_pre
        self.in_s_time = None
        self.in_s_deact_time = None
        self.in_s_time_sec = 0
        self.in_s_deact_time_sec = 0

    async def check_logic(self, process_state):
        " Función de revisión y aplicación de lógica del sensor de entrada "
        try:
            in_s_new = GPIO.input(self.in_s_pin)
            # print('in_sensor:', in_s_new)
            if (
                self.in_s == self.n_pre and in_s_new == self.pre and
                process_state == 'deactive'
            ):
                if self.in_s_time is None:
                    self.in_s_time = datetime.now()
                    self.in_s_time_sec = 0
                else:
                    self.in_s_time_sec = (
                        datetime.now() - self.in_s_time
                    ).total_seconds()
                if self.in_s_time_sec >= self.antibound_sensor:
                    # Envía trama de activación de antena
                    await self.send_msg_mgr.active_ant()
                    # Activa la banda
                    self.motor_mgr.active_motor()
                    # Luces DMX en verde y enciende luz piloto verde
                    self.pilot_mgr.process_activated()
                    self.dmx_mgr.process_activated()
                    process_state = 'active'
                    self.in_s = in_s_new

            if in_s_new == self.n_pre and self.in_s_time is not None:
                self.in_s = in_s_new
                self.in_s_time = None
            if (in_s_new == self.n_pre and process_state == 'active'):
                if self.in_s_deact_time is None:
                    self.in_s_deact_time = datetime.now()
                    self.in_s_deact_time_sec = 0
                else:
                    self.in_s_deact_time_sec = (
                        datetime.now() - self.in_s_deact_time
                    ).total_seconds()
                if self.in_s_deact_time_sec >= self.deactive_time:
                    # Envía trama de desactivación de antena
                    await self.send_msg_mgr.deactive_ant()
                    # Desactiva la banda
                    self.motor_mgr.deactive_motor()
                    # Luces DMX en rojo y enciende luz piloto rojo
                    self.pilot_mgr.process_deactivated()
                    self.dmx_mgr.process_deactivated()
                    process_state = 'deactive'
            if in_s_new == self.pre and self.in_s_deact_time is not None:
                self.in_s_deact_time = None
            return process_state

        except Exception as error:
            print("Excepcion en logica del sensor de entrada:", error)
            print('\nTraceback:', traceback.format_exc())
