"""
    Módulo para manejo de panel de luz dmx:
    - encendido, apagado y configuración del color de la luz por medio de
    serial
    Requirimientos => pyserial~=3.5, dmx485~=1.2.1
"""

import traceback

from dmx import DMX_Serial

class DmxLightManager():
    " Clase para el manejo del panel de luz DMX "

    def __init__(self) -> None:
        # TODO: Coordinar verificación del puerto serial con antenas
        print('Inicializa el dmx')
        try:
            self.dmx_serial = DMX_Serial(port="/dev/ttyUSB1")
            self.dmx_serial.start()
        except Exception as exc_port:
            print('Excepcion al conectar dmx:', exc_port)
            print('\nTraceback:', traceback.format_exc())
        self.green = 24
        self.red = 10

    def _on(self, color):
        " Enciende el panel de luz dmx en un color específico "
        self.dmx_serial.set_data((color,)*1)

    def off(self):
        " Apaga el panel de luz dmx "
        self.dmx_serial.set_data((0,)*1)
        print("Apaga luces DMX")

    def process_activated(self):
        " Establece el panel de luz en verde "
        self._on(self.green)
        print("Aplica color verde al panel de luz DMX")

    def process_deactivated(self):
        " Establece el panel de luz en rojo "
        self._on(self.red)
        print("Aplica color rojo al panel de luz DMX")
