"""
    Módulo para manejo de variables de entorno:
    - obtiene y procesa valores de las variables de entorno
    Requirimientos =>
"""

import os
import traceback
from json import loads


class GetEnvVarValue():
    " Clase dedicada al manejo de variables de entorno "

    def __init__(self) -> None:
        pass

    def get_presence_sensor_pins(self):
        " Método que obtiene los pines de los sensores de presencia "
        try:
            in_s_pin = int(os.environ["IN_SENSOR_PIN"])
            out_s_pin = int(os.environ["OUT_SENSOR_PIN"])
        except Exception as exc:
            print(
                'Excepcion al obtener los pines de sensores de presencia:',
                exc
            )
            print('\nTraceback:', traceback.format_exc())
        return in_s_pin, out_s_pin

    def get_pilot_pins(self):
        " Método que obtiene los pines de las luces pilotos "
        try:
            red_pilot_pin = int(os.environ["RED_PILOT_PIN"])
            green_pilot_pin = int(os.environ["GREEN_PILOT_PIN"])
        except Exception as exc:
            print('Excepcion al obtener los pines de las luces pilotos:', exc)
            print('\nTraceback:', traceback.format_exc())
        return red_pilot_pin, green_pilot_pin

    def get_motor_driver_pin(self):
        " Método que obtiene los pines del motor de la banda "
        try:
            motor_driver_pin = int(os.environ["MOTOR_DRIVER_PIN"])
        except Exception as exc:
            print('Excepcion al obtener el pin del motor de la banda:', exc)
            print('\nTraceback:', traceback.format_exc())
        return motor_driver_pin

    def get_antibound_sensor(self):
        " Método que obtiene el tiempo de antirrebote de sensor (ms)"
        try:
            antibound_sensor = int(os.environ["ANTIBOUND_SENSOR"])*1e-3
        except Exception as exc:
            print(
                'Excepcion al obtener el tiempo de antirrebote de sensor:',
                exc
            )
            print('\nTraceback:', traceback.format_exc())
        return antibound_sensor

    def get_deactive_time(self):
        " Método que obtiene el tiempo de desactivación del proceso (min)"
        try:
            deactive_time = int(os.environ["DEACTIVE_TIME"])*60
        except Exception as exc:
            print(
                "Excepcion al obtener el tiempo de desactivación del proceso:",
                exc
            )
            print('\nTraceback:', traceback.format_exc())
        return deactive_time

    def get_sensor_check_time(self):
        """
            Método que obtiene el tiempo de revisión de los sensores de
            presencia (ms)
        """
        try:
            sensor_check_time = int(os.environ["SENSOR_CHECK_TIME"])*1e-3
        except Exception as exc:
            print(
                """
                Excepcion al obtener el tiempo de revisión de los sensores de
                presencia:
                """, exc
            )
            print('\nTraceback:', traceback.format_exc())
        return sensor_check_time

    def get_read_user_mem(self):
        """
            Método que obtiene variable que habilita o deshabilita la lectura
            de la memoria de usuario en la etiqueta RFID
        """
        try:
            read_user_mem = loads(os.environ["USER_MEMORY"].lower())
        except Exception as exc:
            print(
                """
                    Excepcion al obtener variable que habilita o deshabilita la
                    lectura de la memoria de usuario en la etiqueta RFID:
                """,
                exc
            )
            print('\nTraceback:', traceback.format_exc())
        return read_user_mem
