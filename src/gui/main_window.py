"""
Interface gráfica principal do RAMRefresher
"""

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import threading
import time
from typing import Dict, List, Optional
from PIL import Image, ImageTk
import sys
import os

# Configurar customtkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class RAMRefresherApp:
    """Aplicativo principal do RAMRefresher"""
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        self.root = None
        self.is_running = False
        self.update_thread = None
        
        # Estado da aplicação
        self.auto_refresh_enabled = False
        self.auto_refresh_interval = 300  # 5 minutos
        self.minimize_to_tray = True
        
        # Variáveis para widgets
        self.memory_progress = None
        self.memory_label = None
        self.process_tree = None
        self.refresh_btn = None
        self.status_label = None
        
        # Dados atuais
        self.current_stats = None
        self.current_processes = []
        
    def run(self):
        """Inicia a aplicação GUI"""
        self.root = ctk.CTk()
        self.root.title("RAMRefresher - Otimizador de Memória")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # Ícone da janela (se existir)
        try:
            if os.path.exists("assets/icon.ico"):
                self.root.iconbitmap("assets/icon.ico")
        except:
            pass
        
        # Configurar fechamento
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Criar interface
        self.create_widgets()
        
        # Configurar callbacks do memory manager
        self.setup_callbacks()
        
        # Iniciar atualizações
        self.start_updates()
        
        # Iniciar monitoramento
        self.memory_manager.start_monitoring()
        
        self.is_running = True
        print("🖥️ Interface gráfica iniciada")
        
        # Loop principal
        self.root.mainloop()
    
    def create_widgets(self):
        """Cria todos os widgets da interface"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="🚀 RAMRefresher",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(10, 20))
        
        # Frame de estatísticas de memória
        self.create_memory_stats_frame(main_frame)
        
        # Frame de controles
        self.create_controls_frame(main_frame)
        
        # Frame de processos
        self.create_process_frame(main_frame)
        
        # Frame de status
        self.create_status_frame(main_frame)
    
    def create_memory_stats_frame(self, parent):
        """Cria frame com estatísticas de memória"""
        stats_frame = ctk.CTkFrame(parent)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        # Título da seção
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📊 Uso de Memória RAM",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        stats_title.pack(pady=(10, 5))
        
        # Progress bar de memória
        self.memory_progress = ctk.CTkProgressBar(stats_frame, width=400, height=20)
        self.memory_progress.pack(pady=5)
        
        # Label com detalhes
        self.memory_label = ctk.CTkLabel(
            stats_frame,
            text="Carregando...",
            font=ctk.CTkFont(size=14)
        )
        self.memory_label.pack(pady=(5, 10))
        
        # Frame para estatísticas detalhadas
        details_frame = ctk.CTkFrame(stats_frame)
        details_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Criar grid de estatísticas
        self.stats_labels = {}
        stats_info = [
            ("Memória Total", "total"),
            ("Memória Usada", "used"),
            ("Memória Livre", "free"),
            ("Memória Disponível", "available")
        ]
        
        for i, (label_text, key) in enumerate(stats_info):
            row = i // 2
            col = i % 2
            
            # Label do título
            title_lbl = ctk.CTkLabel(details_frame, text=f"{label_text}:")
            title_lbl.grid(row=row, column=col*2, sticky="w", padx=(10, 5), pady=2)
            
            # Label do valor
            value_lbl = ctk.CTkLabel(details_frame, text="0 GB")
            value_lbl.grid(row=row, column=col*2+1, sticky="w", padx=(0, 10), pady=2)
            
            self.stats_labels[key] = value_lbl
    
    def create_controls_frame(self, parent):
        """Cria frame com controles principais"""
        controls_frame = ctk.CTkFrame(parent)
        controls_frame.pack(fill="x", padx=10, pady=5)
        
        # Título
        controls_title = ctk.CTkLabel(
            controls_frame,
            text="⚡ Controles",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        controls_title.pack(pady=(10, 10))
        
        # Frame para botões
        buttons_frame = ctk.CTkFrame(controls_frame)
        buttons_frame.pack(pady=(0, 10))
        
        # Botão de refresh principal
        self.refresh_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Refresh RAM",
            command=self.manual_refresh,
            font=ctk.CTkFont(size=16, weight="bold"),
            width=150,
            height=40
        )
        self.refresh_btn.grid(row=0, column=0, padx=10, pady=10)
        
        # Botão de refresh agressivo
        aggressive_btn = ctk.CTkButton(
            buttons_frame,
            text="⚡ Refresh Agressivo",
            command=self.aggressive_refresh,
            font=ctk.CTkFont(size=14),
            width=150,
            height=40
        )
        aggressive_btn.grid(row=0, column=1, padx=10, pady=10)
        
        # Switch para auto-refresh
        self.auto_refresh_switch = ctk.CTkSwitch(
            buttons_frame,
            text="Auto-Refresh (5min)",
            command=self.toggle_auto_refresh,
            font=ctk.CTkFont(size=12)
        )
        self.auto_refresh_switch.grid(row=1, column=0, columnspan=2, pady=5)
        
        # Botão de configurações
        settings_btn = ctk.CTkButton(
            buttons_frame,
            text="⚙️ Configurações",
            command=self.open_settings,
            font=ctk.CTkFont(size=12),
            width=120,
            height=30
        )
        settings_btn.grid(row=2, column=0, padx=5, pady=5)
        
        # Botão de sobre
        about_btn = ctk.CTkButton(
            buttons_frame,
            text="ℹ️ Sobre",
            command=self.show_about,
            font=ctk.CTkFont(size=12),
            width=120,
            height=30
        )
        about_btn.grid(row=2, column=1, padx=5, pady=5)
    
    def create_process_frame(self, parent):
        """Cria frame com lista de processos"""
        process_frame = ctk.CTkFrame(parent)
        process_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Título
        process_title = ctk.CTkLabel(
            process_frame,
            text="🔍 Processos (Top 10 por Memória)",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        process_title.pack(pady=(10, 5))
        
        # Frame para controles da tabela
        table_controls = ctk.CTkFrame(process_frame)
        table_controls.pack(fill="x", padx=10, pady=5)
        
        # Combobox para ordenação
        sort_label = ctk.CTkLabel(table_controls, text="Ordenar por:")
        sort_label.pack(side="left", padx=(10, 5))
        
        self.sort_combo = ctk.CTkComboBox(
            table_controls,
            values=["Memória", "CPU", "Nome"],
            command=self.change_sort_order,
            width=120
        )
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.set("Memória")
        
        # Botão para atualizar lista
        refresh_list_btn = ctk.CTkButton(
            table_controls,
            text="🔄",
            command=self.update_process_list,
            width=40,
            height=30
        )
        refresh_list_btn.pack(side="right", padx=10)
        
        # Criar Treeview para processos
        tree_frame = ctk.CTkFrame(process_frame)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Treeview com scrollbar
        tree_container = tk.Frame(tree_frame, bg=tree_frame._fg_color[1])
        tree_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        columns = ("PID", "Nome", "Memória (MB)", "CPU (%)", "Status")
        self.process_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=10)
        
        # Configurar colunas
        self.process_tree.heading("PID", text="PID")
        self.process_tree.heading("Nome", text="Nome do Processo")
        self.process_tree.heading("Memória (MB)", text="Memória (MB)")
        self.process_tree.heading("CPU (%)", text="CPU (%)")
        self.process_tree.heading("Status", text="Status")
        
        self.process_tree.column("PID", width=80, anchor="center")
        self.process_tree.column("Nome", width=200)
        self.process_tree.column("Memória (MB)", width=120, anchor="center")
        self.process_tree.column("CPU (%)", width=80, anchor="center")
        self.process_tree.column("Status", width=100, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview e scrollbar
        self.process_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Menu de contexto
        self.create_context_menu()
    
    def create_context_menu(self):
        """Cria menu de contexto para a lista de processos"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="📊 Detalhes do Processo", command=self.show_process_details)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🔄 Atualizar Lista", command=self.update_process_list)
        
        self.process_tree.bind("<Button-3>", self.show_context_menu)
    
    def create_status_frame(self, parent):
        """Cria frame de status"""
        status_frame = ctk.CTkFrame(parent)
        status_frame.pack(fill="x", padx=10, pady=5)
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="✅ Sistema iniciado - Monitoramento ativo",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5)
    
    def setup_callbacks(self):
        """Configura callbacks do memory manager"""
        self.memory_manager.add_callback('memory_alert', self.on_memory_alert)
        self.memory_manager.add_callback('process_alert', self.on_process_alert)
        self.memory_manager.add_callback('cleanup_complete', self.on_cleanup_complete)
    
    def start_updates(self):
        """Inicia thread de atualizações da interface"""
        self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
        self.update_thread.start()
    
    def update_loop(self):
        """Loop de atualização da interface"""
        while self.is_running:
            try:
                # Atualizar dados
                self.current_stats = self.memory_manager.get_memory_stats()
                self.current_processes = self.memory_manager.get_process_list()[:10]  # Top 10
                
                # Agendar atualização da GUI na thread principal
                if self.root:
                    self.root.after(0, self.update_gui)
                
                time.sleep(2)  # Atualizar a cada 2 segundos
                
            except Exception as e:
                print(f"❌ Erro na atualização: {e}")
                time.sleep(5)
    
    def update_gui(self):
        """Atualiza elementos da GUI (chamado na thread principal)"""
        if not self.current_stats:
            return
        
        try:
            # Atualizar progress bar e label de memória
            percent = self.current_stats.percent_used / 100
            self.memory_progress.set(percent)
            
            # Cores baseadas no uso
            if self.current_stats.percent_used > 90:
                color = "#ff4444"  # Vermelho
            elif self.current_stats.percent_used > 75:
                color = "#ff8800"  # Laranja
            else:
                color = "#44ff44"  # Verde
            
            # Atualizar texto
            used_gb = self.current_stats.used_mb / 1024
            total_gb = self.current_stats.total_mb / 1024
            
            self.memory_label.configure(
                text=f"Uso: {self.current_stats.percent_used:.1f}% ({used_gb:.1f}GB de {total_gb:.1f}GB)"
            )
            
            # Atualizar labels detalhadas
            self.stats_labels["total"].configure(text=f"{total_gb:.1f} GB")
            self.stats_labels["used"].configure(text=f"{used_gb:.1f} GB")
            self.stats_labels["free"].configure(text=f"{self.current_stats.free_mb/1024:.1f} GB")
            self.stats_labels["available"].configure(text=f"{self.current_stats.available_mb/1024:.1f} GB")
            
            # Atualizar lista de processos
            self.update_process_tree()
            
        except Exception as e:
            print(f"❌ Erro ao atualizar GUI: {e}")
    
    def update_process_tree(self):
        """Atualiza a árvore de processos"""
        if not self.current_processes:
            return
        
        # Limpar árvore
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Adicionar processos
        for process in self.current_processes:
            self.process_tree.insert("", "end", values=(
                process.pid,
                process.name,
                f"{process.memory_mb:.1f}",
                f"{process.cpu_percent:.1f}",
                process.status.title()
            ))
    
    def update_process_list(self):
        """Força atualização da lista de processos"""
        try:
            sort_map = {"Memória": "memory", "CPU": "cpu", "Nome": "name"}
            sort_by = sort_map.get(self.sort_combo.get(), "memory")
            
            self.current_processes = self.memory_manager.get_process_list(sort_by=sort_by)[:10]
            self.update_process_tree()
            
        except Exception as e:
            print(f"❌ Erro ao atualizar lista de processos: {e}")
    
    def change_sort_order(self, value):
        """Muda ordem de classificação dos processos"""
        self.update_process_list()
    
    def manual_refresh(self):
        """Executa refresh manual da RAM"""
        self.refresh_btn.configure(state="disabled", text="🔄 Limpando...")
        self.status_label.configure(text="🔄 Executando limpeza de RAM...")
        
        def do_refresh():
            try:
                result = self.memory_manager.refresh_ram(aggressive=False)
                
                # Atualizar interface
                self.root.after(0, lambda: self.on_refresh_complete(result))
                
            except Exception as e:
                self.root.after(0, lambda: self.on_refresh_error(str(e)))
        
        threading.Thread(target=do_refresh, daemon=True).start()
    
    def aggressive_refresh(self):
        """Executa refresh agressivo da RAM"""
        # Confirmar ação
        result = messagebox.askyesno(
            "Refresh Agressivo",
            "O refresh agressivo pode temporariamente impactar a performance.\n\nDeseja continuar?"
        )
        
        if not result:
            return
        
        self.refresh_btn.configure(state="disabled", text="⚡ Limpeza Agressiva...")
        self.status_label.configure(text="⚡ Executando limpeza agressiva de RAM...")
        
        def do_aggressive_refresh():
            try:
                result = self.memory_manager.refresh_ram(aggressive=True)
                self.root.after(0, lambda: self.on_refresh_complete(result))
                
            except Exception as e:
                self.root.after(0, lambda: self.on_refresh_error(str(e)))
        
        threading.Thread(target=do_aggressive_refresh, daemon=True).start()
    
    def on_refresh_complete(self, result):
        """Callback quando refresh é completado"""
        freed_mb = result.get('memory_freed_mb', 0)
        
        self.refresh_btn.configure(state="normal", text="🔄 Refresh RAM")
        
        if freed_mb > 10:
            self.status_label.configure(
                text=f"✅ Limpeza concluída! {freed_mb:.1f}MB liberados"
            )
        else:
            self.status_label.configure(
                text="ℹ️ Limpeza concluída - Sistema já otimizado"
            )
        
        # Resetar status após 5 segundos
        self.root.after(5000, lambda: self.status_label.configure(
            text="✅ Sistema ativo - Monitoramento em execução"
        ))
    
    def on_refresh_error(self, error_msg):
        """Callback quando há erro no refresh"""
        self.refresh_btn.configure(state="normal", text="🔄 Refresh RAM")
        self.status_label.configure(text=f"❌ Erro na limpeza: {error_msg}")
        
        messagebox.showerror("Erro", f"Erro durante limpeza de RAM:\n{error_msg}")
    
    def toggle_auto_refresh(self):
        """Toggle do auto-refresh"""
        self.auto_refresh_enabled = self.auto_refresh_switch.get()
        
        if self.auto_refresh_enabled:
            self.status_label.configure(text="🔄 Auto-refresh ativado (5 minutos)")
            # TODO: Implementar auto-refresh
        else:
            self.status_label.configure(text="⏹️ Auto-refresh desativado")
    
    def show_context_menu(self, event):
        """Mostra menu de contexto"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def show_process_details(self):
        """Mostra detalhes do processo selecionado"""
        selection = self.process_tree.selection()
        if not selection:
            return
        
        item = self.process_tree.item(selection[0])
        values = item['values']
        
        if values:
            pid, name, memory, cpu, status = values
            
            details = f"""
Processo: {name}
PID: {pid}
Memória: {memory} MB
CPU: {cpu}%
Status: {status}
            """
            
            messagebox.showinfo("Detalhes do Processo", details.strip())
    
    def open_settings(self):
        """Abre janela de configurações"""
        # TODO: Implementar janela de configurações
        messagebox.showinfo("Configurações", "Janela de configurações em desenvolvimento")
    
    def show_about(self):
        """Mostra informações sobre o aplicativo"""
        about_text = """
RAMRefresher v1.0

Otimizador inteligente de memória RAM para Windows

Funcionalidades:
• Monitoramento em tempo real
• Detecção de memory leaks
• Limpeza inteligente de RAM
• Notificações de sistema
• Interface moderna

Desenvolvido com Python e CustomTkinter
        """
        messagebox.showinfo("Sobre RAMRefresher", about_text.strip())
    
    def on_memory_alert(self, stats):
        """Callback para alertas de memória"""
        if stats.percent_used > 90:
            self.status_label.configure(text="🚨 Memória crítica! Considere executar limpeza")
    
    def on_process_alert(self, processes):
        """Callback para alertas de processos"""
        if processes:
            top_process = max(processes, key=lambda p: p.memory_mb)
            self.status_label.configure(
                text=f"⚠️ {top_process.name} usando {top_process.memory_mb:.1f}MB"
            )
    
    def on_cleanup_complete(self, result):
        """Callback quando limpeza automática é executada"""
        freed_mb = result.get('memory_freed_mb', 0)
        if freed_mb > 50:
            self.status_label.configure(text=f"🔄 Auto-limpeza: {freed_mb:.1f}MB liberados")
    
    def on_closing(self):
        """Callback quando janela é fechada"""
        if self.minimize_to_tray:
            # TODO: Minimizar para system tray
            self.root.withdraw()
        else:
            self.quit_application()
    
    def quit_application(self):
        """Encerra a aplicação completamente"""
        self.is_running = False
        self.memory_manager.stop_monitoring()
        
        if self.root:
            self.root.quit()
            self.root.destroy()
        
        print("👋 Interface gráfica encerrada")