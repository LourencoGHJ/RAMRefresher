"""
Gerenciador de System Tray para RAMRefresher
"""

import pystray
from pystray import MenuItem as item
from PIL import Image, ImageDraw
import threading
import time
from typing import Optional, Callable
import io
import base64

class SystemTrayManager:
    """Gerenciador do ícone na bandeja do sistema"""
    
    def __init__(self, main_app, memory_manager):
        self.main_app = main_app
        self.memory_manager = memory_manager
        self.icon: Optional[pystray.Icon] = None
        self.running = False
        self.tray_thread: Optional[threading.Thread] = None
        
        # Estado atual
        self.current_memory_percent = 0
        self.is_monitoring = True
        self.auto_refresh_enabled = False
        
        # Criar ícone inicial
        self.icon_image = self.create_memory_icon(0)
        
    def start(self):
        """Inicia o system tray"""
        if self.running:
            return
        
        self.running = True
        
        # Criar menu
        menu = pystray.Menu(
            item('RAMRefresher', self.show_main_window, default=True),
            item('Refresh RAM', self.manual_refresh),
            item('Refresh Agressivo', self.aggressive_refresh),
            pystray.Menu.SEPARATOR,
            item('Monitoramento', self.toggle_monitoring, checked=lambda item: self.is_monitoring),
            item('Auto-Refresh', self.toggle_auto_refresh, checked=lambda item: self.auto_refresh_enabled),
            pystray.Menu.SEPARATOR,
            item('Uso de Memória', self.show_memory_info),
            item('Top Processos', self.show_top_processes),
            pystray.Menu.SEPARATOR,
            item('Configurações', self.open_settings),
            item('Sobre', self.show_about),
            pystray.Menu.SEPARATOR,
            item('Sair', self.quit_application)
        )
        
        # Criar ícone
        self.icon = pystray.Icon(
            "RAMRefresher",
            self.icon_image,
            "RAMRefresher - Otimizador de RAM",
            menu
        )
        
        # Iniciar em thread separada
        self.tray_thread = threading.Thread(target=self._run_tray, daemon=True)
        self.tray_thread.start()
        
        # Iniciar atualizador de ícone
        self.start_icon_updater()
        
        print("📍 System tray iniciado")
    
    def stop(self):
        """Para o system tray"""
        self.running = False
        if self.icon:
            self.icon.stop()
        print("📍 System tray parado")
    
    def _run_tray(self):
        """Executa o system tray"""
        if self.icon:
            self.icon.run()
    
    def start_icon_updater(self):
        """Inicia atualizador do ícone baseado no uso de memória"""
        def update_loop():
            while self.running:
                try:
                    # Obter uso atual de memória
                    stats = self.memory_manager.get_memory_stats()
                    self.current_memory_percent = stats.percent_used
                    
                    # Atualizar ícone se mudou significativamente
                    new_icon = self.create_memory_icon(self.current_memory_percent)
                    if self.icon:
                        self.icon.icon = new_icon
                        
                        # Atualizar tooltip
                        tooltip = f"RAMRefresher - RAM: {self.current_memory_percent:.1f}% ({stats.used_mb/1024:.1f}GB/{stats.total_mb/1024:.1f}GB)"
                        self.icon.title = tooltip
                    
                    time.sleep(5)  # Atualizar a cada 5 segundos
                    
                except Exception as e:
                    print(f"❌ Erro ao atualizar ícone: {e}")
                    time.sleep(10)
        
        update_thread = threading.Thread(target=update_loop, daemon=True)
        update_thread.start()
    
    def create_memory_icon(self, memory_percent: float) -> Image.Image:
        """Cria ícone baseado no percentual de uso de memória"""
        # Tamanho do ícone
        size = 64
        
        # Criar imagem
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Determinar cor baseada no uso de memória
        if memory_percent >= 90:
            color = '#FF4444'  # Vermelho crítico
        elif memory_percent >= 80:
            color = '#FF8800'  # Laranja alto
        elif memory_percent >= 60:
            color = '#FFBB00'  # Amarelo médio
        else:
            color = '#44BB44'  # Verde normal
        
        # Desenhar círculo de fundo
        margin = 4
        draw.ellipse(
            [margin, margin, size-margin, size-margin],
            fill='#2B2B2B',
            outline=color,
            width=3
        )
        
        # Desenhar barra de progresso circular
        if memory_percent > 0:
            # Calcular ângulo (0-360 graus)
            angle = (memory_percent / 100) * 360
            
            # Desenhar arco de progresso
            draw.pieslice(
                [margin+2, margin+2, size-margin-2, size-margin-2],
                start=-90,  # Começar do topo
                end=-90 + angle,
                fill=color
            )
            
            # Desenhar círculo interno para fazer "donut"
            inner_margin = margin + 12
            draw.ellipse(
                [inner_margin, inner_margin, size-inner_margin, size-inner_margin],
                fill='#2B2B2B'
            )
        
        # Desenhar texto com percentual (se houver espaço)
        if memory_percent >= 0:
            text = f"{int(memory_percent)}"
            
            # Tentar diferentes tamanhos de fonte
            try:
                from PIL import ImageFont
                
                # Fonte pequena para caber no ícone
                try:
                    font = ImageFont.truetype("arial.ttf", 12)
                except:
                    font = ImageFont.load_default()
                
                # Calcular posição central do texto
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                x = (size - text_width) // 2
                y = (size - text_height) // 2
                
                # Desenhar texto com outline para legibilidade
                for adj in range(-1, 2):
                    for adj2 in range(-1, 2):
                        if adj != 0 or adj2 != 0:
                            draw.text((x+adj, y+adj2), text, font=font, fill='#000000')
                
                draw.text((x, y), text, font=font, fill='#FFFFFF')
                
            except:
                # Fallback sem fonte específica
                draw.text((size//2-6, size//2-6), text, fill='#FFFFFF')
        
        return image
    
    def show_main_window(self, icon=None, item=None):
        """Mostra janela principal"""
        if self.main_app and self.main_app.root:
            self.main_app.root.deiconify()
            self.main_app.root.lift()
            self.main_app.root.focus_force()
    
    def manual_refresh(self, icon=None, item=None):
        """Executa refresh manual"""
        def do_refresh():
            try:
                result = self.memory_manager.refresh_ram(aggressive=False)
                freed_mb = result.get('memory_freed_mb', 0)
                
                # Mostrar notificação
                if self.icon:
                    if freed_mb > 10:
                        self.icon.notify(f"✅ RAM Limpa!\n{freed_mb:.1f}MB liberados")
                    else:
                        self.icon.notify("ℹ️ RAM já otimizada")
                        
            except Exception as e:
                if self.icon:
                    self.icon.notify(f"❌ Erro na limpeza:\n{str(e)}")
        
        threading.Thread(target=do_refresh, daemon=True).start()
    
    def aggressive_refresh(self, icon=None, item=None):
        """Executa refresh agressivo"""
        def do_aggressive():
            try:
                result = self.memory_manager.refresh_ram(aggressive=True)
                freed_mb = result.get('memory_freed_mb', 0)
                
                if self.icon:
                    if freed_mb > 10:
                        self.icon.notify(f"⚡ Limpeza Agressiva!\n{freed_mb:.1f}MB liberados")
                    else:
                        self.icon.notify("ℹ️ Sistema já otimizado")
                        
            except Exception as e:
                if self.icon:
                    self.icon.notify(f"❌ Erro na limpeza:\n{str(e)}")
        
        threading.Thread(target=do_aggressive, daemon=True).start()
    
    def toggle_monitoring(self, icon=None, item=None):
        """Toggle do monitoramento"""
        self.is_monitoring = not self.is_monitoring
        
        if self.is_monitoring:
            self.memory_manager.start_monitoring()
            if self.icon:
                self.icon.notify("🔍 Monitoramento ativado")
        else:
            self.memory_manager.stop_monitoring()
            if self.icon:
                self.icon.notify("⏹️ Monitoramento desativado")
    
    def toggle_auto_refresh(self, icon=None, item=None):
        """Toggle do auto-refresh"""
        self.auto_refresh_enabled = not self.auto_refresh_enabled
        
        if self.auto_refresh_enabled:
            if self.icon:
                self.icon.notify("🔄 Auto-refresh ativado")
            # TODO: Implementar auto-refresh
        else:
            if self.icon:
                self.icon.notify("⏹️ Auto-refresh desativado")
    
    def show_memory_info(self, icon=None, item=None):
        """Mostra informações de memória"""
        try:
            stats = self.memory_manager.get_memory_stats()
            
            info = f"""Uso de Memória:
{stats.percent_used:.1f}% utilizada

Total: {stats.total_mb/1024:.1f} GB
Usada: {stats.used_mb/1024:.1f} GB
Livre: {stats.free_mb/1024:.1f} GB
Disponível: {stats.available_mb/1024:.1f} GB"""
            
            if self.icon:
                self.icon.notify(info)
                
        except Exception as e:
            if self.icon:
                self.icon.notify(f"❌ Erro ao obter info: {str(e)}")
    
    def show_top_processes(self, icon=None, item=None):
        """Mostra top processos"""
        try:
            processes = self.memory_manager.get_process_list()[:5]  # Top 5
            
            info = "Top 5 Processos (Memória):\n\n"
            for i, proc in enumerate(processes, 1):
                info += f"{i}. {proc.name}\n   {proc.memory_mb:.1f} MB\n"
            
            if self.icon:
                self.icon.notify(info)
                
        except Exception as e:
            if self.icon:
                self.icon.notify(f"❌ Erro ao obter processos: {str(e)}")
    
    def open_settings(self, icon=None, item=None):
        """Abre configurações"""
        # Mostrar janela principal e abrir configurações
        self.show_main_window()
        if self.main_app:
            self.main_app.open_settings()
    
    def show_about(self, icon=None, item=None):
        """Mostra sobre"""
        if self.icon:
            about_text = """RAMRefresher v1.0

Otimizador inteligente de RAM
Monitoramento em tempo real
Detecção de memory leaks
Limpeza automática

🚀 Sistema ativo"""
            
            self.icon.notify(about_text)
    
    def quit_application(self, icon=None, item=None):
        """Encerra aplicação"""
        self.running = False
        
        if self.icon:
            self.icon.notify("👋 Encerrando RAMRefresher...")
        
        # Parar componentes
        self.memory_manager.stop_monitoring()
        
        # Encerrar aplicação principal
        if self.main_app:
            self.main_app.quit_application()
        
        # Parar tray
        if self.icon:
            self.icon.stop()
    
    def notify_alert(self, title: str, message: str):
        """Envia notificação via system tray"""
        if self.icon and self.running:
            self.icon.notify(f"{title}\n{message}")
    
    def update_tooltip(self, text: str):
        """Atualiza tooltip do ícone"""
        if self.icon:
            self.icon.title = text