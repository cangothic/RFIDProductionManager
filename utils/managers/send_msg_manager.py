"""
    Módulo para envío de mensajes a módulos IoT Hub:
    - conformación y envío de mensajes a rutas específicas
    Requirimientos => dispositivo IoT Edge
"""

import json

from azure.iot.device import Message


class SendMsgManager():
    " Clase que administra el envío de mensajes de módulos IoT Hub "

    def __init__(self, module_client):
        self.module_client = module_client


    async def send_general_state(self):
        " Envía mensaje a módulos para informar sobre el estado general "
        msg_dict = {"general_state": True}
        msg_json = json.dumps(msg_dict, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "module_check")
        print("Mensaje de estado general enviado")

    async def active_ant(self):
        " Envía mensaje a RFID Reader Manager para activación de antenas "
        msg_dict = {"action": "active"}
        msg_json = json.dumps(msg_dict, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "ant_action")
        print("Mensaje de activacion de antenas enviado")

    async def deactive_ant(self):
        " Envía mensaje a RFID Reader Manager para desactivación de antenas "
        msg_dict = {"action": "deactive"}
        msg_json = json.dumps(msg_dict, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "ant_action")
        print("Mensaje de desactivacion de antenas enviado")

    async def send_tags(self, list_info_tags):
        " Envía mensaje con información de etiqueta a GHT Disconected Manager "
        msg_list = list_info_tags
        msg_json = json.dumps(msg_list)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "generateLabel")
        # print("Mensaje de etiquetas enviado")
