#!/usr/bin/env python3
"""
RAMRefresher - Otimizador Inteligente de Memória RAM
Autor: Sistema de IA
Versão: 1.0.0
"""

import os
import sys
import threading
import time
from pathlib import Path

# Adicionar o diretório src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.gui.main_window import RAMRefresherApp
from src.core.memory_manager import MemoryManager
from src.core.system_tray import SystemTrayManager

def main():
    """Função principal do aplicativo"""
    try:
        # Verificar se está sendo executado como administrador (necessário para algumas operações de memória)
        if os.name == 'nt':
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("⚠️  Aviso: Execute como administrador para funcionalidades completas")
        
        # Inicializar gerenciador de memória
        memory_manager = MemoryManager()
        
        # Inicializar aplicativo GUI
        app = RAMRefresherApp(memory_manager)
        
        # Inicializar system tray
        tray_manager = SystemTrayManager(app, memory_manager)
        
        # Iniciar aplicativo
        print("🚀 Iniciando RAMRefresher...")
        app.run()
        
    except KeyboardInterrupt:
        print("\n👋 Encerrando RAMRefresher...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()