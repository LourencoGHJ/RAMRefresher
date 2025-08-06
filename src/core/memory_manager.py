"""
Módulo de gerenciamento inteligente de memória RAM
"""

import psutil
import gc
import os
import time
import threading
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict, deque

@dataclass
class ProcessInfo:
    """Informações de um processo"""
    pid: int
    name: str
    memory_mb: float
    cpu_percent: float
    memory_percent: float
    status: str
    create_time: float
    
@dataclass
class MemoryStats:
    """Estatísticas de memória do sistema"""
    total_mb: float
    available_mb: float
    used_mb: float
    free_mb: float
    percent_used: float
    cached_mb: float
    buffers_mb: float

class MemoryManager:
    """Gerenciador inteligente de memória RAM"""
    
    def __init__(self):
        self.process_history = defaultdict(lambda: deque(maxlen=10))  # Histórico de uso por processo
        self.memory_threshold = 80.0  # Threshold para limpeza automática (%)
        self.process_threshold = 500.0  # Threshold por processo (MB)
        self.monitoring = False
        self.monitor_thread = None
        self.callbacks = {
            'memory_alert': [],
            'process_alert': [],
            'cleanup_complete': []
        }
        
    def get_memory_stats(self) -> MemoryStats:
        """Obtém estatísticas atuais de memória"""
        memory = psutil.virtual_memory()
        
        return MemoryStats(
            total_mb=memory.total / (1024**2),
            available_mb=memory.available / (1024**2),
            used_mb=memory.used / (1024**2),
            free_mb=memory.free / (1024**2),
            percent_used=memory.percent,
            cached_mb=getattr(memory, 'cached', 0) / (1024**2),
            buffers_mb=getattr(memory, 'buffers', 0) / (1024**2)
        )
    
    def get_process_list(self, sort_by='memory') -> List[ProcessInfo]:
        """Obtém lista de processos ordenada por uso de memória ou CPU"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent', 'memory_percent', 'status', 'create_time']):
            try:
                info = proc.info
                if info['memory_info'] is not None:
                    memory_mb = info['memory_info'].rss / (1024**2)
                    
                    process_info = ProcessInfo(
                        pid=info['pid'],
                        name=info['name'] or 'Unknown',
                        memory_mb=memory_mb,
                        cpu_percent=info['cpu_percent'] or 0.0,
                        memory_percent=info['memory_percent'] or 0.0,
                        status=info['status'] or 'unknown',
                        create_time=info['create_time'] or 0.0
                    )
                    
                    processes.append(process_info)
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Ordenar por critério especificado
        if sort_by == 'memory':
            processes.sort(key=lambda x: x.memory_mb, reverse=True)
        elif sort_by == 'cpu':
            processes.sort(key=lambda x: x.cpu_percent, reverse=True)
        elif sort_by == 'name':
            processes.sort(key=lambda x: x.name.lower())
            
        return processes
    
    def detect_memory_leaks(self) -> List[ProcessInfo]:
        """Detecta possíveis memory leaks analisando tendências de uso"""
        suspicious_processes = []
        current_processes = {p.pid: p for p in self.get_process_list()}
        
        for pid, process in current_processes.items():
            # Adicionar ao histórico
            self.process_history[pid].append({
                'timestamp': time.time(),
                'memory_mb': process.memory_mb,
                'cpu_percent': process.cpu_percent
            })
            
            history = list(self.process_history[pid])
            if len(history) >= 5:  # Precisa de pelo menos 5 amostras
                # Calcular tendência de crescimento de memória
                memory_values = [h['memory_mb'] for h in history]
                
                # Verificar crescimento constante
                if self._is_growing_trend(memory_values):
                    # Verificar se crescimento é significativo
                    growth_rate = (memory_values[-1] - memory_values[0]) / len(memory_values)
                    if growth_rate > 10:  # Crescimento > 10MB por amostra
                        suspicious_processes.append(process)
        
        return suspicious_processes
    
    def _is_growing_trend(self, values: List[float], min_growth=0.8) -> bool:
        """Verifica se há uma tendência de crescimento nos valores"""
        if len(values) < 3:
            return False
            
        increasing_count = 0
        for i in range(1, len(values)):
            if values[i] > values[i-1]:
                increasing_count += 1
                
        return (increasing_count / (len(values) - 1)) >= min_growth
    
    def get_memory_hogs(self, threshold_mb: float = None) -> List[ProcessInfo]:
        """Identifica processos que consomem muita memória"""
        threshold = threshold_mb or self.process_threshold
        processes = self.get_process_list()
        
        return [p for p in processes if p.memory_mb > threshold]
    
    def refresh_ram(self, aggressive: bool = False) -> Dict[str, float]:
        """
        Realiza limpeza inteligente da RAM
        
        Args:
            aggressive: Se True, realiza limpeza mais agressiva
            
        Returns:
            Dict com estatísticas da limpeza
        """
        stats_before = self.get_memory_stats()
        
        # 1. Garbage Collection do Python
        collected = gc.collect()
        
        # 2. Limpar cache de sistema (Windows)
        if os.name == 'nt':
            try:
                import ctypes
                from ctypes import wintypes
                
                # SetProcessWorkingSetSize para reduzir working set
                kernel32 = ctypes.windll.kernel32
                current_process = kernel32.GetCurrentProcess()
                kernel32.SetProcessWorkingSetSize(current_process, -1, -1)
                
                if aggressive:
                    # EmptyWorkingSet para outros processos (requer privilégios)
                    self._empty_working_sets()
                    
            except Exception:
                pass  # Falha silenciosa se não tiver privilégios
        
        # 3. Forçar flush de buffers
        try:
            if hasattr(os, 'sync'):
                os.sync()
        except:
            pass
            
        # 4. Aguardar um momento para estabilizar
        time.sleep(1)
        
        stats_after = self.get_memory_stats()
        
        # Calcular economia
        memory_freed = stats_before.used_mb - stats_after.used_mb
        
        result = {
            'memory_freed_mb': max(0, memory_freed),
            'gc_objects_collected': collected,
            'memory_before_mb': stats_before.used_mb,
            'memory_after_mb': stats_after.used_mb,
            'percent_before': stats_before.percent_used,
            'percent_after': stats_after.percent_used
        }
        
        # Notificar callbacks
        self._notify_callbacks('cleanup_complete', result)
        
        return result
    
    def _empty_working_sets(self):
        """Tenta reduzir working set de processos (requer privilégios de admin)"""
        try:
            import ctypes
            from ctypes import wintypes
            
            # Abrir handle para processos e tentar reduzir working set
            for proc in psutil.process_iter(['pid']):
                try:
                    if proc.info['pid'] != os.getpid():  # Não mexer no próprio processo
                        handle = ctypes.windll.kernel32.OpenProcess(0x1F0FFF, False, proc.info['pid'])
                        if handle:
                            ctypes.windll.kernel32.SetProcessWorkingSetSize(handle, -1, -1)
                            ctypes.windll.kernel32.CloseHandle(handle)
                except:
                    continue
        except:
            pass
    
    def start_monitoring(self, interval: float = 5.0):
        """Inicia monitoramento automático"""
        if self.monitoring:
            return
            
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval,))
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Para monitoramento automático"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
    
    def _monitor_loop(self, interval: float):
        """Loop principal de monitoramento"""
        while self.monitoring:
            try:
                # Verificar uso geral de memória
                stats = self.get_memory_stats()
                if stats.percent_used > self.memory_threshold:
                    self._notify_callbacks('memory_alert', stats)
                
                # Verificar processos suspeitos
                memory_hogs = self.get_memory_hogs()
                if memory_hogs:
                    self._notify_callbacks('process_alert', memory_hogs)
                
                # Detectar memory leaks
                leaks = self.detect_memory_leaks()
                if leaks:
                    self._notify_callbacks('process_alert', leaks)
                
                time.sleep(interval)
                
            except Exception as e:
                print(f"Erro no monitoramento: {e}")
                time.sleep(interval)
    
    def add_callback(self, event_type: str, callback):
        """Adiciona callback para eventos"""
        if event_type in self.callbacks:
            self.callbacks[event_type].append(callback)
    
    def remove_callback(self, event_type: str, callback):
        """Remove callback"""
        if event_type in self.callbacks and callback in self.callbacks[event_type]:
            self.callbacks[event_type].remove(callback)
    
    def _notify_callbacks(self, event_type: str, data):
        """Notifica callbacks registrados"""
        for callback in self.callbacks.get(event_type, []):
            try:
                callback(data)
            except Exception as e:
                print(f"Erro em callback {event_type}: {e}")
    
    def get_system_info(self) -> Dict:
        """Obtém informações gerais do sistema"""
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return {
            'cpu_count': psutil.cpu_count(),
            'cpu_freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else {},
            'memory_total_gb': memory.total / (1024**3),
            'swap_total_gb': swap.total / (1024**3) if swap.total > 0 else 0,
            'boot_time': psutil.boot_time(),
            'process_count': len(psutil.pids())
        }