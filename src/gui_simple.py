#!/usr/bin/env python3
"""
GUI simple con tkinter puro - compatible con todas las versiones de macOS
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
import sys
import time
import re

# Añadir paths
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)
os.chdir(parent_dir)

from injector import RobloxInjector
from security_checker import LuaSecurityChecker

class SimpleLoader:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Roblox Lua Injector")
        self.root.geometry("900x700")
        self.root.configure(bg="#0d0d0d")
        
        # Colores
        self.bg_color = "#0d0d0d"
        self.accent_green = "#00ff88"
        self.accent_cyan = "#00d4ff"
        self.text_color = "#00ff88"
        self.error_color = "#ff4444"
        self.warn_color = "#ffaa00"
        
        self.injector = RobloxInjector()
        self.security_checker = LuaSecurityChecker()
        self.current_script = None
        self.roblox_connected = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal
        main = tk.Frame(self.root, bg=self.bg_color, padx=15, pady=15)
        main.pack(fill="both", expand=True)
        
        # Título
        title = tk.Label(main, text="ROBLOX LUA INJECTOR", 
                        font=("Helvetica", 22, "bold"),
                        fg=self.accent_cyan, bg=self.bg_color)
        title.pack(pady=(0, 5))
        
        subtitle = tk.Label(main, text="Professional Loader by r00tedbrain", 
                           font=("Helvetica", 10),
                           fg=self.accent_green, bg=self.bg_color)
        subtitle.pack(pady=(0, 10))
        
        # Estado
        self.status_label = tk.Label(main, text="● Roblox: Desconectado",
                                    font=("Helvetica", 12, "bold"),
                                    fg=self.error_color, bg=self.bg_color)
        self.status_label.pack(pady=5)
        
        # Botones principales
        btn_frame = tk.Frame(main, bg=self.bg_color)
        btn_frame.pack(pady=15)
        
        btn_style = {
            "font": ("Helvetica", 11, "bold"),
            "width": 16,
            "height": 2,
            "relief": "flat",
            "cursor": "hand2"
        }
        
        tk.Button(btn_frame, text="🔍 Buscar Roblox", 
                 command=self.scan_roblox,
                 bg="#1a1a1a", fg=self.accent_green,
                 activebackground="#2a2a2a", activeforeground=self.accent_green,
                 **btn_style).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="📁 Cargar Script", 
                 command=self.load_script,
                 bg="#1a1a1a", fg=self.accent_green,
                 activebackground="#2a2a2a", activeforeground=self.accent_green,
                 **btn_style).pack(side="left", padx=5)
        
        self.exec_btn = tk.Button(btn_frame, text="▶ EJECUTAR", 
                                 command=self.execute_script,
                                 bg=self.accent_green, fg="#000000",
                                 activebackground="#00cc70", activeforeground="#000000",
                                 state="disabled", **btn_style)
        self.exec_btn.pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="⚡ 99noches.lua", 
                 command=lambda: self.load_file("scripts/99noches.lua"),
                 bg="#1a1a1a", fg=self.accent_cyan,
                 activebackground="#2a2a2a", activeforeground=self.accent_cyan,
                 **btn_style).pack(side="left", padx=5)
        
        # Segunda fila de botones
        btn_frame2 = tk.Frame(main, bg=self.bg_color)
        btn_frame2.pack(pady=5)
        
        tk.Button(btn_frame2, text="🔒 Verificar Seguridad", 
                 command=self.verify_security,
                 bg="#1a1a1a", fg=self.warn_color,
                 activebackground="#2a2a2a", activeforeground=self.warn_color,
                 font=("Helvetica", 10), width=20, height=1,
                 relief="flat", cursor="hand2").pack(side="left", padx=5)
        
        tk.Button(btn_frame2, text="🗑️ Limpiar Consola", 
                 command=self.clear_console,
                 bg="#1a1a1a", fg=self.text_color,
                 activebackground="#2a2a2a", activeforeground=self.text_color,
                 font=("Helvetica", 10), width=20, height=1,
                 relief="flat", cursor="hand2").pack(side="left", padx=5)
        
        # Archivo actual
        self.file_label = tk.Label(main, text="📄 Ningún archivo cargado",
                                  font=("Helvetica", 11), 
                                  fg=self.accent_green, bg=self.bg_color)
        self.file_label.pack(pady=10)
        
        # Panel dividido: Editor y Consola
        paned = tk.PanedWindow(main, orient=tk.VERTICAL, bg=self.bg_color,
                              sashwidth=5, sashrelief="flat")
        paned.pack(fill="both", expand=True)
        
        # Frame del Editor
        editor_frame = tk.Frame(paned, bg=self.bg_color)
        
        editor_label = tk.Label(editor_frame, text="📝 EDITOR DE CÓDIGO",
                               font=("Helvetica", 10, "bold"),
                               fg=self.accent_cyan, bg=self.bg_color)
        editor_label.pack(anchor="w", pady=(0, 5))
        
        self.editor = scrolledtext.ScrolledText(editor_frame, 
                                               bg="#0a0a0a", fg=self.accent_green,
                                               insertbackground=self.accent_green,
                                               font=("Consolas", 11),
                                               wrap=tk.WORD,
                                               relief="flat",
                                               selectbackground=self.accent_cyan,
                                               selectforeground="#000000")
        self.editor.pack(fill="both", expand=True)
        
        paned.add(editor_frame, height=300)
        
        # Frame de la Consola/Debug
        console_frame = tk.Frame(paned, bg=self.bg_color)
        
        console_label = tk.Label(console_frame, text="💻 CONSOLA DEBUG",
                                font=("Helvetica", 10, "bold"),
                                fg=self.accent_cyan, bg=self.bg_color)
        console_label.pack(anchor="w", pady=(5, 5))
        
        self.console = scrolledtext.ScrolledText(console_frame, 
                                                bg="#050505", fg=self.accent_green,
                                                font=("Consolas", 10),
                                                wrap=tk.WORD,
                                                relief="flat",
                                                state="disabled",
                                                height=12)
        self.console.pack(fill="both", expand=True)
        
        # Configurar tags de colores para la consola
        self.console.tag_config("info", foreground=self.accent_green)
        self.console.tag_config("success", foreground=self.accent_cyan)
        self.console.tag_config("error", foreground=self.error_color)
        self.console.tag_config("warn", foreground=self.warn_color)
        self.console.tag_config("debug", foreground="#888888")
        self.console.tag_config("timestamp", foreground="#666666")
        
        paned.add(console_frame, height=200)
        
        # Barra de estado inferior
        status_bar = tk.Frame(main, bg="#111111", height=25)
        status_bar.pack(fill="x", pady=(10, 0))
        
        self.status_text = tk.Label(status_bar, text="Listo", 
                                   font=("Helvetica", 9),
                                   fg=self.accent_green, bg="#111111")
        self.status_text.pack(side="left", padx=10)
        
        # Créditos
        credits_label = tk.Label(status_bar, text="© 2025 r00tedbrain", 
                                font=("Helvetica", 9, "bold"),
                                fg=self.accent_cyan, bg="#111111")
        credits_label.pack(side="right", padx=10)
        
        version_label = tk.Label(status_bar, text="v1.0 | macOS", 
                                font=("Helvetica", 9),
                                fg="#555555", bg="#111111")
        version_label.pack(side="right", padx=10)
        
        # Log inicial
        self.log("Sistema iniciado correctamente", "success")
        self.log("Interfaz gráfica cargada", "info")
        self.log("Esperando acciones del usuario...", "debug")
        
    def log(self, msg, level="info"):
        """Añade un mensaje a la consola con timestamp y colores"""
        self.console.config(state="normal")
        
        timestamp = time.strftime("%H:%M:%S")
        
        # Prefijos según nivel
        prefixes = {
            "info": "[INFO]",
            "success": "[OK]",
            "error": "[ERROR]",
            "warn": "[WARN]",
            "debug": "[DEBUG]"
        }
        
        prefix = prefixes.get(level, "[LOG]")
        
        # Insertar timestamp
        self.console.insert(tk.END, f"[{timestamp}] ", "timestamp")
        # Insertar prefijo con color
        self.console.insert(tk.END, f"{prefix} ", level)
        # Insertar mensaje con color
        self.console.insert(tk.END, f"{msg}\n", level)
        
        self.console.see(tk.END)
        self.console.config(state="disabled")
        
        # Actualizar barra de estado
        self.status_text.config(text=msg[:50] + "..." if len(msg) > 50 else msg)
        
    def clear_console(self):
        """Limpia la consola"""
        self.console.config(state="normal")
        self.console.delete("1.0", tk.END)
        self.console.config(state="disabled")
        self.log("Consola limpiada", "debug")
        
    def scan_roblox(self):
        """Busca el proceso de Roblox"""
        self.log("Buscando proceso de Roblox...", "info")
        self.status_text.config(text="Buscando Roblox...")
        
        process = self.injector.find_roblox_process()
        
        if process:
            self.roblox_connected = True
            self.status_label.config(text="● Roblox: Conectado", fg=self.accent_green)
            self.log(f"Proceso de Roblox encontrado (PID: {process.pid})", "success")
            self.log("Listo para inyectar scripts", "info")
        else:
            self.roblox_connected = False
            self.status_label.config(text="● Roblox: Desconectado", fg=self.error_color)
            self.log("No se encontró ningún proceso de Roblox", "error")
            self.log("Asegúrate de que Roblox esté ejecutándose", "warn")
            
    def load_script(self):
        """Abre diálogo para cargar script"""
        self.log("Abriendo selector de archivos...", "debug")
        
        filepath = filedialog.askopenfilename(
            title="Seleccionar script Lua",
            filetypes=[("Lua files", "*.lua"), ("All files", "*.*")],
            initialdir="scripts/lua"
        )
        
        if filepath:
            self.load_file(filepath)
        else:
            self.log("Selección cancelada", "debug")
            
    def load_file(self, filepath):
        """Carga un archivo en el editor"""
        self.log(f"Cargando archivo: {filepath}", "info")
        
        try:
            if not os.path.exists(filepath):
                self.log(f"Archivo no encontrado: {filepath}", "error")
                return
                
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", content)
            self.current_script = filepath
            
            filename = os.path.basename(filepath)
            lines = len(content.split('\n'))
            chars = len(content)
            
            self.file_label.config(text=f"📄 {filename}")
            self.exec_btn.config(state="normal")
            
            self.log(f"Script cargado: {filename}", "success")
            self.log(f"Tamaño: {lines} líneas, {chars} caracteres", "debug")
            
        except Exception as e:
            self.log(f"Error al cargar archivo: {str(e)}", "error")
            
    def verify_security(self):
        """Verifica la seguridad del script cargado"""
        if not self.current_script:
            self.log("No hay script cargado para verificar", "warn")
            return
            
        self.log("Iniciando verificación de seguridad...", "info")
        
        try:
            content = self.editor.get("1.0", tk.END)
            report = self.security_checker.check_code(content)
            
            self.log(f"Puntuación de seguridad: {report['security_score']}/100", "info")
            
            if report['safe']:
                self.log("✅ Script seguro - No se detectaron amenazas", "success")
            else:
                self.log("⚠️ Se detectaron posibles problemas", "warn")
                
            if report['errors']:
                for error in report['errors']:
                    self.log(f"❌ Línea {error['line']}: {error['pattern']}", "error")
                    
            if report['warnings']:
                for warning in report['warnings']:
                    self.log(f"⚠️ {warning['pattern']}", "warn")
                    
            if report['urls_found']:
                self.log(f"🔗 URLs detectadas: {len(report['urls_found'])}", "info")
                for url in report['urls_found'][:3]:
                    self.log(f"   → {url}", "debug")
                    
        except Exception as e:
            self.log(f"Error en verificación: {str(e)}", "error")
            
    def execute_script(self):
        """Ejecuta el script cargado"""
        if not self.current_script:
            self.log("No hay script cargado", "error")
            return
            
        if not self.roblox_connected:
            self.log("Roblox no está conectado", "error")
            self.log("Haz clic en 'Buscar Roblox' primero", "warn")
            return
        
        filename = os.path.basename(self.current_script)
        self.log(f"Preparando ejecución: {filename}", "info")
        self.log("Inyectando código en proceso de Roblox...", "info")
        
        try:
            # Guardar contenido actual del editor
            content = self.editor.get("1.0", tk.END)
            
            self.log("Enviando payload al proceso...", "debug")
            success = self.injector.execute_script(script_path=self.current_script)
            
            if success:
                self.log("✅ Script ejecutado correctamente", "success")
                self.log("El código ha sido inyectado en Roblox", "info")
            else:
                self.log("❌ Error al ejecutar el script", "error")
                self.log("Verifica que Roblox siga ejecutándose", "warn")
                
        except Exception as e:
            self.log(f"Excepción durante ejecución: {str(e)}", "error")
            
    def run(self):
        """Ejecuta la aplicación"""
        self.root.mainloop()

def main():
    app = SimpleLoader()
    app.run()

if __name__ == "__main__":
    main()
