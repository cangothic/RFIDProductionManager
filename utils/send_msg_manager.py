import json

from azure.iot.device import Message

class SendMsgManager():

    def __init__(self, module_client):
        self.module_client = module_client
        pass

    async def active_ant(self):
        msg_dict = {"action": "active"}
        msg_json = json.dumps(msg_dict, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "ant_action")
        print("Mensaje de activacion de antenas enviado")

    async def deactive_ant(self):
        msg_dict = {"action": "deactive"}
        msg_json = json.dumps(msg_dict, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "ant_action")
        print("Mensaje de activacion de antenas enviado")

    async def send_tags(self, list_info_tags):
        msg_list = list_info_tags
        msg_json = json.dumps(msg_list, indent=4, sort_keys=True, default=str)
        msg = Message(msg_json)
        await self.module_client.send_message_to_output(msg, "generateLabel")
        print("Mensaje de activacion de antenas enviado")
