#! /usr/bin/env python

import csv
from jinja2 import Template
from nornir import InitNornir
from nornir_netmiko import netmiko_send_config, netmiko_send_command
from nornir.core.filter import F
from nornir_utils.plugins.functions import print_result, print_title

source_file = "./switchport.csv"
interface_template_file = "./template.j2"

# Cadena que contendrá la configuración final completa de todas las interfaces
interface_configs = ""

# Abrir el archivo de plantilla Jinja (como texto) y crear un objeto Template de Jinja
with open(interface_template_file) as f:
    interface_template = Template(f.read(), keep_trailing_newline=True)

# Abrir el archivo CSV que contiene los datos
with open(source_file) as f:
    # Usar DictReader para acceder a los datos del CSV
    reader = csv.DictReader(f)
    # Por cada fila en el CSV, generar la configuración de la interfaz usando la plantilla Jinja
    for row in reader:
        interface_config = interface_template.render(
            interface = row["Interface"],
            vlan = row["VLAN"],
            server = row["Server"],
            link = row["Link"],
            purpose = row["Purpose"]
        )

        # Agregar esta configuración de interfaz a la configuración completa
        interface_configs += interface_config

# Guardar la configuración final en un archivo
with open("interface_configs.txt", "w") as f:
    f.write(interface_configs)
print("Archivo de configuración generado")

# Inicializar Nornir con el archivo de configuración
nr = InitNornir(config_file="./config.yaml")

def config(task):
    
    # Ejecuta la tarea de enviar la configuración desde un archivo
    task.run(task=netmiko_send_config, config_file="interface_configs.txt")

# Filtrar los dispositivos en función del grupo "Juan"
devices = nr.filter(F(groups__contains="Juan") and F(groups__contains="Switches"))

# Ejecutar la función "config" en los dispositivos filtrados
results = devices.run(task=config)

# Imprimir un título para indicar el despliegue de la configuración
print_title("Realizando la configuración")

# Imprimir los resultados de las tareas en los dispositivos
print_result(results)
