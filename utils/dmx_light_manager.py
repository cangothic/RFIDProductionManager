"""
    Módulo para manejo de panel de luz dmx:
    - encendido, apagado y configuración del color de la luz por medio de
    serial
    Requirimientos => pyserial~=3.5, dmx485~=1.2.1
"""

import dmx


class DmxLightManager():
    " Clase para el manejo del panel de luz DMX "

    def __init__(self) -> None:
        # TODO: Implementar verificación del puerto serial
        print('Inicializa el dmx')
        self.dmx_serial = dmx.DMX_Serial()
        self.dmx_serial.start()
        self.green = 24
        self.red = 10

    def _on(self, color):
        self.dmx_serial.set_data((color,)*1)
    
    def off(self):
        self.dmx_serial.set_data((0,)*1)
        print(f"Apaga luces DMX")

    def process_activated(self):
        " Establece el panel de luz en verde "
        self._on(self.green)
        print("Aplica color verde al panel de luz DMX")

    def process_deactivated(self):
        " Establece el panel de luz en rojo "
        self._on(self.red)
        print("Aplica color rojo al panel de luz DMX")
