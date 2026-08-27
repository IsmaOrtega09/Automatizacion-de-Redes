import textfsm
import json
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir.core.filter import F
from nornir_utils.plugins.functions import print_result

nr = InitNornir(config_file="config.yaml")

def analizar_salida(task):
    # Ejecutar comando
    salida = task.run(task=netmiko_send_command, command_string="show ip interface brief")

    # Cargar plantilla TextFSM
    with open("./show_ip_int_brief.textfsm") as template:
        parser = textfsm.TextFSM(template)
        datos = parser.ParseText(salida.result)

        headers = parser.header
        parsed_output = [dict(zip(headers, entry)) for entry in datos]

        # Imprimir en formato JSON
        print(f"\n--- Resultado en {task.host.name} ---")
        print(json.dumps(parsed_output, indent=4))

devices = nr.filter(F(groups__contains="Juan") & F(groups__contains="Switches"))
resultado = devices.run(task=analizar_salida)
#print_result(resultado)
