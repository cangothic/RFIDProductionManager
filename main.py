"""
    Módulo dedicado a logica de funcionamiento del proyecto RFID Producción:
    - Revisión de sensores de entrada y salida
    - Envía acción de activar o desactivar antenas
    - Recepción de etiquetas leídas, desglose y envío a la nube
    Requirimientos => pymongo~=3.11.4, pyserial~=3.5

"""

import asyncio
import sys
import threading
import traceback
import os
import json
from datetime import datetime, timedelta
import RPi.GPIO as GPIO

from azure.iot.device import MethodResponse
from azure.iot.device.aio import IoTHubModuleClient

from utils.send_msg_manager import SendMsgManager
from utils.tags_manager import GetInfoTags
from utils.peripheral_config import PeripheralConfig
from utils.env_var_manager import GetEnvVarValue
from utils.motor_driver_manager import MotorDriverManager
from utils.iothub_client_initialization import IothubClientInit
from utils.in_sensor_logic import InSensorLogic


TIME_CHECK_SENSOR = int(os.environ["TIME_CHECK_SENSOR"]) # ms
ANTIBOUND_SENSOR = int(os.environ["ANTIBOUND_SENSOR"]) # ms

n_pre = 1
pre = 0
process_state = 'deactive'

async def main():
    """     """

    try:
        print("------ Configuraciones iniciales RFID Production Manager ------")

        # if sys.version < "3.7.0":
        #     raise Exception(
        #         f"The sample requires python 3.5.3+.\
        #             Current version of Python: {sys.version}"
        #     )

        # module_client = IoTHubModuleClient.create_from_edge_environment()
        # await module_client.connect()
        # finished = threading.Event()
        module_client, finished = IothubClientInit.get_module_client()

        print("------ Inicio sistema RFID Reader Manager ------")

        PeripheralConfig.set_peripherals()

        send_msg_mgr = SendMsgManager(module_client)
        get_info_tags = GetInfoTags()
        motor_mgr = MotorDriverManager()
        in_sensor_logic = InSensorLogic(pre, n_pre, send_msg_mgr, motor_mgr)

        IN_S_PIN, OUT_S_PIN = GetEnvVarValue.get_presence_sensor_pins()

        async def check_sensor_in():
            global process_state
            while True:
                await asyncio.sleep(TIME_CHECK_SENSOR*1e-3)
                in_sensor_logic(process_state)

        async def check_sensor_out():
            # TODO: Mover logica sensor de salida a clase
            # TODO: Probar instancias como atributos 
            global process_state
            out_s = n_pre
            out_s_time = None
            while True:
                await asyncio.sleep(TIME_CHECK_SENSOR*1e-3)
                try:
                    out_s_new = GPIO.input(OUT_S_PIN)
                    print('out_sensor:', out_s_new)
                    if (
                        out_s == n_pre and out_s_new == pre and
                        process_state == 'active'
                    ):
                        if out_s_time == None:
                            out_s_time = datetime.now()
                            out_s_time_ms = 0
                        else:
                            out_s_time_ms = (
                                datetime.now() - out_s_time
                            ).total_seconds()
                        if out_s_time_ms >= ANTIBOUND_SENSOR*1e-3:
                            # Desactiva la banda
                            motor_mgr.deactive_motor()
                            out_s = out_s_new
                            out_s_time = None
                    if (
                        out_s == pre and out_s_new == n_pre and
                        process_state == 'active'
                    ): 
                        if out_s_time == None:
                            out_s_time = datetime.now()
                            out_s_time_ms = 0
                        else:
                            out_s_time_ms = (
                                datetime.now() - out_s_time
                            ).total_seconds()
                        if out_s_time_ms >= ANTIBOUND_SENSOR*1e-3:
                            # Activa la banda
                            motor_mgr.active_motor()
                            out_s = out_s_new
                            out_s_time = None

                    elif out_s_new == n_pre and out_s_time is not None:
                        out_s = out_s_new
                        out_s_time = None

                except Exception as error:
                    print("Excepcion en revision del sensor salida", error)
                    print('\nTraceback:', traceback.format_exc())

        async def tags_actions(message):
            print("\nRecibe etiquetas")
            tags = json.loads(message.data)["tags"]
            list_info_tags = get_info_tags.get_info(tags)
            if list_info_tags != []:
                print('Envia info a desconectado:', list_info_tags)
                await send_msg_mgr.send_tags(list_info_tags)
            else:
                print("No hay etiquetas validas")

        async def message_handler(message):
            """ Función para manejar los mensajes que recibe el módulo IoT """
            dic_entradas = {"tags_event": tags_actions}
            try:
                metodo = dic_entradas[message.input_name]
                await metodo(message)
            except KeyError:
                print("Mensaje recibido en entrada desconocida")

        async def default(method_request):
            """ Función a ejecutar para un método directo desconocido """
            method_response = MethodResponse.create_from_method_request(
                method_request, 404, "Not Found"
            )
            await module_client.send_method_response(method_response)

        async def ping(method_request):
            """ Función de ping del módulo IoT """
            print("-- Metodo directo 'ping' --")
            method_response = MethodResponse.create_from_method_request(
                method_request, 200, "OK"
            )
            await module_client.send_method_response(method_response)

        async def method_handler(method_request):
            """ Función para manejar los métodos directos """
            diccionario = {"ping": ping}
            metodo = method_request.name
            try:
                await diccionario[metodo](method_request)
            except KeyError:
                print(f"-- Metodo directo '{metodo}' no encontrado --")
                await default(method_request)

        module_client.on_message_received = message_handler
        module_client.on_method_request_received = method_handler

        tasks = [
            asyncio.create_task(check_sensor_in()),
            asyncio.create_task(check_sensor_out())
        ]
        listeners = await asyncio.gather(*tasks, return_exceptions=True)
        listeners.cancel()

        finished.wait()
        await module_client.shutdown()
    except Exception as exc:
        print('Excepcion en funcion "main":', exc)
        print('\nTraceback:', traceback.format_exc())
        raise


if __name__ == "__main__":
    asyncio.run(main())
