"""
    Módulo dedicado a logica de funcionamiento del proyecto RFID Producción:
    - Invoca la revisión de sensores de entrada y salida
    - Recepción de etiquetas leídas, desglose y envío a la nube
    Requirimientos =>
"""

import asyncio
import traceback
import json

from azure.iot.device import MethodResponse

from utils.config_init.iothub_client_initialization import IothubClientInit
from utils.config_init.peripheral_config import PeripheralConfig
from utils.config_init.modules_check import ModulesCheck
from utils.managers.env_var_manager import GetEnvVarValue
from utils.managers.motor_driver_manager import MotorDriverManager
from utils.managers.send_msg_manager import SendMsgManager
from utils.managers.tags_manager import GetInfoTags
from utils.logics.in_sensor_logic import InSensorLogic
from utils.logics.out_sensor_logic import OutSensorLogic


async def main():
    " Función principal del módulo RFIDProductionManager "

    try:
        print("----- Configuraciones iniciales RFID Production Manager -----")
        module_client, finished = await IothubClientInit().get_module_client()

        pre = 0
        n_pre = 1
        process_state = 'deactive'
        get_env_var = GetEnvVarValue()
        get_info_tags = GetInfoTags(get_env_var.get_read_user_mem())
        send_msg_mgr = SendMsgManager(module_client)
        motor_mgr = MotorDriverManager(get_env_var)
        in_sensor_logic = InSensorLogic(
            pre, n_pre, send_msg_mgr, motor_mgr, get_env_var
        )
        out_sensor_logic = OutSensorLogic(pre, n_pre, motor_mgr, get_env_var)
        sensor_check_time = get_env_var.get_sensor_check_time()
        PeripheralConfig(get_env_var).set_peripherals()
        motor_mgr.deactive_motor()
        modules_check = ModulesCheck(send_msg_mgr)

        async def check_sensor_in(sensor_check_time):
            nonlocal process_state
            while True:
                await asyncio.sleep(sensor_check_time)
                process_state = await in_sensor_logic.check_logic(
                    process_state
                )

        async def check_sensor_out(sensor_check_time):
            nonlocal process_state
            while True:
                await asyncio.sleep(sensor_check_time)
                await out_sensor_logic.check_logic(process_state)

        async def tags_actions(message):
            # print("\nRecibe etiquetas")
            tags = json.loads(message.data)["tags"]
            print('Cantidad de etiquetas recibidas:', len(tags))
            list_info_tags = get_info_tags.get_info(tags)
            if list_info_tags:
                # print('Envia info a desconectado:', list_info_tags)
                await send_msg_mgr.send_tags(list_info_tags)
            else:
                print("No hay etiquetas validas")

        async def message_handler(message):
            """ Función para manejar los mensajes que recibe el módulo IoT """
            dic_entradas = {
                "tags_event": tags_actions,
                "module_check": modules_check.update_module_state
            }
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

        await modules_check.check_general_state()

        print("------ Inicio sistema RFID Production Manager ------")
        tasks = [
            asyncio.create_task(check_sensor_in(sensor_check_time)),
            asyncio.create_task(check_sensor_out(sensor_check_time))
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
