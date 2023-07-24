"""
    Módulo para verificar estado de módulos de la solución:
    - verifica que los demás módulos han completado la inicialización
    Requirimientos =>
"""
import asyncio


class ModulesCheck():
    """
        Clase dedicada a la verificación de la inicialización de los otros
        módulos
    """
    def __init__(self, send_msg_mgr):
        self.ready = False
        self.modules = {
            "RFIDReaderManager": False,
            "GHTDisconnectedManager": False,
            "DBSynchronization": False
        }
        self.send_msg_mgr = send_msg_mgr

    async def module_check(self):
        " Verifica el estado de todos los módulos "
        print("verifica")
        if False not in self.modules.values():
            self.ready = True

    async def update_module_state(self, message):
        " Actualiza estado de inicialización de módulo"
        print("\nRecibe mensaje para actualizacion de estado de modulo")
        # data = json.loads(message.data)
        data = message
        print('data:', data)
        if data["state"]:
            self.modules[data["module"]] = data["state"]
        await self.module_check()

    async def check_general_state(self):
        " Revisa si el sistema está listo "
        while not self.ready:
            print("Faltan modulos")
            await asyncio.sleep(5)
        await self.send_msg_mgr.send_general_state()
        return
