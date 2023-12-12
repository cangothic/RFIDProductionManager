"""
    Módulo para manejo de etiquetas RFID:
    - Desglose de etiquetas RFID
    Requirimientos =>
"""
from datetime import datetime
from datetime import timedelta

class GetInfoTags():
    " Clase dedicada al manejo y desglose de etiquetas RFID "
    def __init__(self, read_user_mem):
        self.read_user_mem = read_user_mem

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

    def get_dec(self, dec_frame):
        " Obtiene los valores decimales de una sección de etiqueta RFID "
        if dec_frame:
            return int(''.join(format(i, '02x') for i in dec_frame), 16)
        return 0

    def get_hex(self, dec_frame):
        " Obtiene los valores decimales de una sección de etiqueta RFID "
        if dec_frame:
            return ''.join(format(i, '02x') for i in dec_frame)
        return 0

    def get_date(self, date_frame):
        " Obtiene la fecha apartir de los valores de etiqueta RFID "
        if date_frame:
            year = 2000+self.get_dec(date_frame[0:1])
            month = self.get_dec(date_frame[1:2])
            day = self.get_dec(date_frame[2:3])
            hour = self.get_dec(date_frame[3:4])
            minute = self.get_dec(date_frame[4:5])
            sec = self.get_dec(date_frame[5:6])
            date = datetime(year, month, day, hour, minute, sec)
            return date.isoformat()

    def get_unix_date(self, date_frame):
        " Obtiene la fecha apartir de los valores de etiqueta RFID "
        date = datetime.now()
        date = date.replace(
            day=date_frame[0], hour=date_frame[1], minute=date_frame[2]
        )
        date = date.isoformat(timespec="minutes")
        return date

    def info_epc_user_mem(self):
        " Define diccionario de posiciones al leer las memorias epc y user "
        pos_dic = {
            "IdTagContainer": [9, 12+1],
            "IdTypeContainer": [13, 13+1],
            "IdTagZone": [21, 28+1],
            "IdTagCutter": [29, 33+1],
            "IdSupervisor": [34, 37+1],
            "Date": [38, 43+1],
            "Amount": [44, 45+1],
            "IdTypeAmount": [46, 46+1],
            "IdProduct": [47, 50+1]
        }
        return pos_dic

    ## Desglose para version 4
    def info_epc_mem(self):
        " Define diccionario de posiciones al leer la memoria epc "
        pos_dic = {
            "IdTagContainer": [9, 11+1],
            "IdTagZone": [12, 14+1],
            "IdTagCutter": [15, 16+1],
            "Date": [17, 19+1],
            "Amount": [20, 22+1],
            "IdProduct": [23, 24+1]
        }
        return pos_dic

    def get_info(self, tags):
        " Desglosa la información de la etiqueta RFID "
        print("Desglosa la informacion de las etiquetas")
        list_info_tags = []
        amt_tags_ant = {}
        if self.read_user_mem:
            min_len_tag = 51
            dic_pos = self.info_epc_user_mem()
        else:
            min_len_tag = 9+ 16 + 2
            dic_pos = self.info_epc_mem()

        for tag in tags:
            if len(tag) == min_len_tag:
                antenna_id = self.get_antenna_id(tag)
                info_tag = {}
                info_tag_dec = {}
                for key, value in dic_pos.items():
                    if key != "Date":
                        # info_tag[key] = self.get_dec(tag[value[0]: value[1]])
                        info_tag[key] = self.get_hex(tag[value[0]: value[1]])
                        info_tag_dec[key] = self.get_dec(tag[value[0]: value[1]])
                    else:
                        # info_tag[key] = self.get_date(tag[value[0]: value[1]])
                        info_tag[key] = self.get_unix_date(tag[value[0]: value[1]])
                        info_tag_dec[key] = self.get_unix_date(tag[value[0]: value[1]])
                print('Info Tag:', info_tag_dec)
                if antenna_id not in amt_tags_ant:
                    amt_tags_ant[antenna_id] = 1
                else:
                    amt_tags_ant[antenna_id] += 1
                list_info_tags.append(info_tag_dec)
                print('list_info_tags:', list_info_tags)
            else:
                print('Tamaño de tag no definido:', len(tag))
        # if list_info_tags:
        #     self.print_amt_tag_ant(amt_tags_ant)

        return list_info_tags

# a = 'cc0200200514004000021ef30350cd3746b58143b149f5be95bd91'
# b = [[int(i,16) for i in a]]
# a = [[204, 2, 0, 32, 5, 41, 0, 52, 0, 204, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 199]]
# get_info = GetInfoTags(False)
# b = get_info.get_info(a)
# print(b)
