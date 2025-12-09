import sys
import os

# Adiciona o diretório atual ao path para importar os módulos locais
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from vehicle_speed_mc.gui.app import VehicleSpeedApp

def main():
    app = VehicleSpeedApp()
    app.mainloop()

if __name__ == "__main__":
    main()
