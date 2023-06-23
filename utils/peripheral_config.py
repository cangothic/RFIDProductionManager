"""
    Módulo para configuración de periféricos:
    - Configuración de sistema GPIO
    - Configuración de pines de sensores de presencia
    - Configuración de pines de luces piloto
    Requirimientos => dockerfile presenta como imagen base la imagen
    "wigacontaineriotedge.azurecr.io/pythongpio"
"""
import RPi.GPIO as GPIO

from utils.env_var_manager import GetEnvVarValue

class PeripheralConfig():
    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

    def _set_presence_sensors():
        " Obtiene y configura los pines de sensores de presencia "
        in_s_pin, out_s_pin = GetEnvVarValue.get_presence_sensor_pins()
        GPIO.setup(in_s_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        GPIO.setup(out_s_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    def _set_pilot_lights():
        " Obtiene y configura los pines de luces piloto "
        red_pilot_pin, green_pilot_pin = GetEnvVarValue.get_pilot_pins()
        GPIO.setup(red_pilot_pin, GPIO.OUT)
        GPIO.setup(green_pilot_pin, GPIO.OUT)

    def _set_motor_driver():
        " Obtiene y configura los pines de luces piloto "
        motor_driver_pin = GetEnvVarValue.get_motor_driver_pin()
        GPIO.setup(motor_driver_pin, GPIO.OUT)

    def set_peripherals(self):
        " Configura los pines de todos los periféricos "
        self._set_presence_sensors()
        self._set_pilot_lights()
        self._set_motor_driver()