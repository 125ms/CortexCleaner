import os
import shutil
import logging
import psutil
import customtkinter as ctk
from tkinter import messagebox


logging.basicConfig(
    filename='cortex_activity.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

class CorteXCleaner(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración estética y de ventana
        self.title("CorteX Desktop Organizer & Monitor - V1.2")
        self.geometry("540x650")
        ctk.set_appearance_mode("dark")
        
        try:
            self.iconbitmap("logo_cortex.ico")
        except:
            pass

        # Categorías de organización
        self.extensions = {
            "Imagenes": [".jpg", ".jpeg", ".png", ".gif", ".ico", ".svg"],
            "Documentos": [".pdf", ".docx", ".txt", ".xlsx", ".pptx", ".csv"],
            "Instaladores": [".exe", ".msi"],
            "Comprimidos": [".zip", ".rar", ".7z", ".tar"],
            "Proyectos_UTC": [".py", ".cpp", ".java", ".sql", ".pkt", ".vhd"],
            "Multimedia": [".mp3", ".mp4", ".wav", ".mov"]
        }

        
        self.logo_label = ctk.CTkLabel(self, text="CorteX Desings", font=("Courier", 28, "bold"), text_color="#00D4FF")
        self.logo_label.pack(pady=(20, 10))

        
        self.storage_label = ctk.CTkLabel(self, text="Estado del Disco C:", font=("Roboto", 12, "bold"))
        self.storage_label.pack(pady=(10, 0))

        self.storage_bar = ctk.CTkProgressBar(self, width=400)
        self.storage_bar.pack(pady=5)
        
        self.btn_check_disk = ctk.CTkButton(self, text="ACTUALIZAR DISCO", command=self.update_disk_info, 
                                          fg_color="#333333", height=28, font=("Roboto", 11))
        self.btn_check_disk.pack(pady=(0, 15))

       
        self.status_box = ctk.CTkTextbox(self, width=460, height=180, font=("Consolas", 12), border_width=2)
        self.status_box.pack(pady=10)
        self.status_box.configure(state="disabled")

        
        self.btn_organize = ctk.CTkButton(
            self, text="EJECUTAR LIMPIEZA TOTAL", command=self.start_organizing,
            fg_color="#005F73", hover_color="#0A9396", font=("Roboto", 14, "bold"), height=45
        )
        self.btn_organize.pack(pady=10)

        self.btn_game_mode = ctk.CTkButton(
            self, text="MODO GAMING (LIBERAR RAM)", command=self.activate_game_mode, 
            fg_color="#9B2226", hover_color="#AE2012", font=("Roboto", 14, "bold"), height=45
        )
        self.btn_game_mode.pack(pady=10)

        
        self.desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
        
        
        self.update_disk_info()

    def log(self, message):
        """Muestra el mensaje en la GUI y lo guarda permanentemente en el archivo .log"""
        self.status_box.configure(state="normal")
        self.status_box.insert("end", f">>> {message}\n")
        self.status_box.see("end")
        self.status_box.configure(state="disabled")
        self.update_idletasks()
        logging.info(message)

    def update_disk_info(self):
        """Monitorea el espacio en disco usando psutil"""
        usage = psutil.disk_usage('C:')
        percent_used = usage.percent / 100
        free_gb = usage.free / (1024**3)

        self.storage_bar.set(percent_used)
        self.storage_label.configure(text=f"Disco C: {free_gb:.2f} GB Libres ({usage.percent}% en uso)")
        
        if usage.percent > 90:
            self.storage_bar.configure(progress_color="red")
            self.log("ALERTA: Espacio en disco casi lleno.")
        else:
            self.storage_bar.configure(progress_color="#00D4FF")

    def start_organizing(self):
        self.log("Iniciando escaneo de escritorio...")
        files = [f for f in os.listdir(self.desktop_path) if os.path.isfile(os.path.join(self.desktop_path, f))]
        
        if not files:
            self.log("Escritorio ya optimizado.")
            return

        count = 0
        folders_to_hide = set()

        for filename in files:
            if filename.endswith(".lnk") or "CorteX" in filename or filename.endswith(".py") or filename.endswith(".log"):
                continue

            file_path = os.path.join(self.desktop_path, filename)
            _, extension = os.path.splitext(filename)

            for folder_name, ext_list in self.extensions.items():
                if extension.lower() in ext_list:
                    dest_folder = os.path.join(self.desktop_path, folder_name)
                    if not os.path.exists(dest_folder):
                        os.makedirs(dest_folder)
                    
                    try:
                        shutil.move(file_path, os.path.join(dest_folder, filename))
                        self.log(f"ORGANIZADO: {filename}")
                        folders_to_hide.add(dest_folder)
                        count += 1
                        break
                    except:
                        self.log(f"ERROR: {filename} ocupado.")

        for folder in folders_to_hide:
            os.system(f'attrib +h "{folder}"')

        self.update_disk_info()
        messagebox.showinfo("CorteX Desings", f"Limpieza completada.\n{count} archivos movidos.")

    def activate_game_mode(self):
        self.log("Iniciando Modo Gaming...")
        apps_to_kill = ["msedge.exe", "chrome.exe", "Discord.exe", "Spotify.exe", "Calculator.exe"]
        count = 0

        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] in apps_to_kill:
                    proc.kill()
                    self.log(f"CERRADO: {proc.info['name']}")
                    count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        if count > 0:
            self.log(f"Optimización completa. {count} apps cerradas.")
            messagebox.showinfo("CorteX Gaming", "RAM Liberada para gaming.")
        else:
            self.log("No se encontraron procesos basura activos.")

if __name__ == "__main__":
    app = CorteXCleaner()
    app.mainloop()