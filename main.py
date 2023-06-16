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


TIME_CHECK_SENSOR = int(os.environ["TIME_CHECK_SENSOR"]) # ms
ANTIBOUND_SENSOR = int(os.environ["ANTIBOUND_SENSOR"]) # ms
DEACTIVE_TIME = int(os.environ["DEACTIVE_TIME"]) # m
IN_S_PIN = int(os.environ["SENSOR_IN_PIN"])
OUT_S_PIN = int(os.environ["SENSOR_OUT_PIN"])

n_pre = 1
pre = 0
process_state = 'deactive'

async def main():
    """
    """

    try:
        print("------ Configuraciones iniciales RFID Reader Manager ------")

        if sys.version < "3.7.0":
            raise Exception(
                f"The sample requires python 3.5.3+.\
                    Current version of Python: {sys.version}"
            )

        module_client = IoTHubModuleClient.create_from_edge_environment()
        await module_client.connect()
        finished = threading.Event()

        print("------ Inicio sistema RFID Reader Manager ------")

        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(IN_S_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)  # Entry
        GPIO.setup(OUT_S_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)  # Entry

        send_msg_mgr = SendMsgManager(module_client)
        get_info_tags = GetInfoTags()

        # print('Consulta serial')
        # light = LightManager().connect_serial()
        # print('Conecta dmx')
        # dmx = DMX(light)

        async def check_sensor_in():
            global process_state
            in_s = n_pre
            in_s_time = None
            in_s_deact_time = None
            while True:
                await asyncio.sleep(TIME_CHECK_SENSOR*1e-3)
                try:
                    in_s_new = GPIO.input(IN_S_PIN)
                    print('in_sensor:', in_s_new)
                    if (
                        in_s == n_pre and in_s_new == pre and
                        process_state == 'deactive'
                    ):
                        if in_s_time == None:
                            in_s_time = datetime.now()
                            in_s_time_ms = 0
                        else:
                            in_s_time_ms = (
                                datetime.now() - in_s_time
                            ).total_seconds()
                        if in_s_time_ms >= ANTIBOUND_SENSOR*1e-3:
                            # Envía trama de activación de antena al módulo de lectura
                            await send_msg_mgr.active_ant()
                            # Activa la banda
                            print("Activa banda")
                            # Luces DMX en verde y enciende luz piloto verde
                            process_state = 'active'
                            in_s = in_s_new

                    if in_s_new == n_pre and in_s_time is not None:
                        in_s = in_s_new
                        in_s_time = None
                    if (
                        in_s_new == n_pre and process_state == 'active'
                    ):
                        if in_s_deact_time == None:
                            in_s_deact_time = datetime.now()
                            in_s_deact_time_min = 0
                        else:
                            in_s_deact_time_min = (
                                datetime.now() - in_s_deact_time
                            ).total_seconds()
                        if in_s_deact_time_min >= DEACTIVE_TIME*60:
                            # Envía trama de desactivación de antena al módulo de lectura
                            await send_msg_mgr.deactive_ant()
                            # Desactiva la banda
                            print("Desactiva banda")
                            # Luces DMX en rojo, apaga luz piloto verde y enciende luz piloto rojo
                            process_state = 'deactive'
                    if in_s_new == pre and in_s_deact_time is not None:
                        in_s_deact_time = None

                except Exception as error:
                    print("Excepcion en revision del sensor entrada", error)
                    print('\nTraceback:', traceback.format_exc())

        async def check_sensor_out():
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
                            print("Desactiva banda")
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
                            print("Activa banda")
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

        # This will trigger when a Direct Method Request for "shutdown" is sent
        # NOTE: This sample will NOT exit until a Direct Method Request is sent
        finished.wait()
        # Once it is received, shut down the client
        await module_client.shutdown()
    except Exception as exc:
        print('Excepcion en funcion "main":', exc)
        print('\nTraceback:', traceback.format_exc())
        raise


if __name__ == "__main__":
    asyncio.run(main())
