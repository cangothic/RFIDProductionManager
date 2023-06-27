"""
    Módulo para manejo de etiquetas RFID:
    - Desglose de etiquetas RFID
    Requirimientos =>
"""

class GetInfoTags():
    " Clase dedicada al manejo y desglose de etiquetas RFID "
    def __init__(self):
        pass

    def get_antenna_id(self, tag):
        " Obtiene la dirección de la antena que lee la etiqueta RFID "
        if tag[1] < 255:
            antenna_id = tag[1]
        else:
            antenna_id = int(''.join(format(i, '02x') for i in tag[1:2]), 16)
        return antenna_id

    def print_amt_tag_ant(self, amt_tags_ant):
        " Imprime la cantidad de etiquetas leídas por cada antena "
        print('Cantidad de etiquetas por antena')
        for i in sorted(amt_tags_ant.items()):
            print(f'Antenna id: {i[0]} registra {i[1]} tags')

    def get_int_dec(self, dec_frame):
        " Obtiene los valores decimales de una sección de etiqueta RFID "
        return int(''.join(format(i, '02x') for i in dec_frame),16)

    def get_info(self, tags):
        " Desglosa la información de la etiqueta RFID "
        print("Desglosa la informacion de las etiquetas")
        list_info_tags = []
        amt_tags_ant = {}
        for tag in tags:
            if len(tag) >= 48:

                antenna_id = self.get_antenna_id(tag)

                epc_tag = tag[9:21]
                user_tag = tag[21:47]
                info_tag = {
                    "IdTagContainer": self.get_int_dec(epc_tag[0:4]),
                    "IdTypeContainer": self.get_int_dec(epc_tag[4:5]),
                    "IdTagZone": self.get_int_dec(user_tag[0:8]),
                    "IdTagCutter": self.get_int_dec(user_tag[8:13]),
                    "IdSupervisor": self.get_int_dec(user_tag[13:17]),
                    "Date": self.get_int_dec(user_tag[17:22]),
                    "Amount": self.get_int_dec(user_tag[22:24]),
                    "IdTypeAmount": self.get_int_dec(user_tag[24:25]),
                    "IdProduct": self.get_int_dec(user_tag[25:29])
                }
                print('Info Tag:', info_tag)

                if antenna_id not in amt_tags_ant:
                    amt_tags_ant[antenna_id] = 1
                else:
                    amt_tags_ant[antenna_id] += 1

                list_info_tags.append(info_tag)
        if list_info_tags:
            self.print_amt_tag_ant(amt_tags_ant)

        return list_info_tags
