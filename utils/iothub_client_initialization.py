"""
    Módulo para inicialización de cliente de iot hub:
    Requirimientos => 
"""
import sys
import threading

from azure.iot.device.aio import IoTHubModuleClient

class IothubClientInit():
    def __init__(self):
        if sys.version < "3.7.0":
            raise Exception(
                f"The sample requires python 3.5.3+.\
                    Current version of Python: {sys.version}"
            )
    
    async def get_module_client():
        module_client = IoTHubModuleClient.create_from_edge_environment()
        await module_client.connect()
        finished = threading.Event()
        return module_client, finished
