"""
    Módulo para manejo de etiquetas RFID:
    - Desglose de etiquetas RFID
    Requirimientos =>
"""
from datetime import datetime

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
        if dec_frame:
            return int(''.join(format(i, '02x') for i in dec_frame))
        return 0

    def get_date(self, date_frame):
        " Obtiene la fecha apartir de los valores de etiqueta RFID "
        if date_frame:
            year = 2000+self.get_int_dec(date_frame[0:1])
            month = self.get_int_dec(date_frame[1:2])
            day = self.get_int_dec(date_frame[2:3])
            hour = self.get_int_dec(date_frame[3:4])
            minute = self.get_int_dec(date_frame[4:5])
            sec = self.get_int_dec(date_frame[5:6])
            date = datetime(year, month, day, hour, minute, sec)
            return date.isoformat()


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
                    "Date": self.get_date(user_tag[17:23]),
                    "Amount": self.get_int_dec(user_tag[23:25]),
                    "IdTypeAmount": self.get_int_dec(user_tag[25:26]),
                    "IdProduct": self.get_int_dec(user_tag[26:30])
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

# a = [[204, 2, 0, 32, 5, 41, 0, 52, 0, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 4, 0, 0, 0, 0, 35, 6, 38, 8, 36, 16, 0, 40, 0, 199]]
# get_info = GetInfoTags()
# b = get_info.get_info(a)
