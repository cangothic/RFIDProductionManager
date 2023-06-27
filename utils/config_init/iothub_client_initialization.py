"""
    Módulo para inicialización de cliente de iot hub:
    - verificación de la versión de python requerida
    - Obtención del cliente
    Requirimientos => dispositivo IoT Edge
"""
import sys
import threading

from azure.iot.device.aio import IoTHubModuleClient


class IothubClientInit():
    " Clase dedicada a la obtención del cliente de módulo de IoT Hub "
    def __init__(self):
        try:
            if (
                sys.version_info[0] < 3 or
                (sys.version_info[0] == 3 and sys.version_info[1] < 7)
            ):
                raise PythonVersionException
        except PythonVersionException:
            print(
                "The sample requires python 3.7. Current version of Python:",
                {sys.version}
            )


    async def get_module_client(self):
        " Obtiene el cliente de módulo de IoT Hub"
        module_client = IoTHubModuleClient.create_from_edge_environment()
        await module_client.connect()
        finished = threading.Event()
        return module_client, finished


class PythonVersionException(Exception):
    "Clase de Expeción llamada al no usar la versión de python 3.7+ requerida"
    pass
