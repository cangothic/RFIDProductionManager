"""
    Módulo para manejo de etiquetas RFID:
    - Desglose de etiquetas RFID
    Requirimientos =>
"""

class GetInfoTags():
    def __init__(self):
        pass

    def get_antenna_id(self, tag):
        if tag[1] < 255:
            antenna_id = tag[1]
        else:
            antenna_id = int(''.join(format(i, '02x') for i in tag[1:2]), 16)
        return antenna_id

    def print_amt_tag_ant(self, amt_tags_ant):
        print('Cantidad de etiquetas por antena')
        for i in sorted(amt_tags_ant.items()):
            print(f'Antenna id: {i[0]} registra {i[1]} tags')

    def get_info(self, tags):
        print("Desglosa la informacion de las etiquetas")
        list_info_tags = []
        amt_tags_ant = {}
        for tag in tags:
            if len(tag) >= 48:

                antenna_id = self.get_antenna_id(tag)

                # epc_tag = ''.join(format(i, '02x') for i in tag[9:21])
                epc_tag = tag[9:21]
                user_tag = tag[21:47]
                info_tag = {
                    "idTagContainer": ''.join(chr(i) for i in epc_tag[0:4]),
                    "id_type_container": ''.join(chr(i) for i in epc_tag[4:5]),
                    "idTagZone": ''.join(chr(i) for i in user_tag[0:8]),
                    "idTagCutter": ''.join(
                        chr(i) for i in user_tag[8:13]
                    ),
                    "id_supervisor": ''.join(
                        chr(i) for i in user_tag[13:17]
                    ),
                    "Date": ''.join(chr(i) for i in user_tag[17:22]),
                    "Amount": ''.join(chr(i) for i in user_tag[22:24]),
                    "IdTypeAmount": ''.join(
                        chr(i) for i in user_tag[24:25]
                    ),
                    "IdProduct": ''.join(chr(i) for i in user_tag[25:29])
                }
                print('Info Tag:', info_tag)

                if antenna_id not in amt_tags_ant.keys():
                    amt_tags_ant[antenna_id] = 1
                else:
                    amt_tags_ant[antenna_id] += 1

                list_info_tags.append(info_tag)
        # self.print_amt_tag_ant(amt_tags_ant)

        return list_info_tags
