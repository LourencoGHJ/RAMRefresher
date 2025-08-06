"""
Sistema avançado de monitoramento de processos e detecção de anomalias
"""

import psutil
import time
import threading
from typing import Dict, List, Set, Optional, Callable
from dataclasses import dataclass, field
from collections import defaultdict, deque
from enum import Enum
import statistics

class AlertType(Enum):
    """Tipos de alertas do sistema"""
    MEMORY_LEAK = "memory_leak"
    HIGH_MEMORY = "high_memory"
    HIGH_CPU = "high_cpu"
    SUSPICIOUS_BEHAVIOR = "suspicious_behavior"
    SYSTEM_OVERLOAD = "system_overload"

@dataclass
class ProcessAlert:
    """Alerta de processo"""
    alert_type: AlertType
    pid: int
    process_name: str
    message: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    timestamp: float
    details: Dict = field(default_factory=dict)

@dataclass
class ProcessMetrics:
    """Métricas históricas de um processo"""
    pid: int
    name: str
    memory_history: deque = field(default_factory=lambda: deque(maxlen=50))
    cpu_history: deque = field(default_factory=lambda: deque(maxlen=50))
    io_history: deque = field(default_factory=lambda: deque(maxlen=20))
    first_seen: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)
    alert_count: int = 0
    is_whitelisted: bool = False

class ProcessMonitor:
    """Monitor avançado de processos com detecção inteligente de anomalias"""
    
    def __init__(self):
        self.process_metrics: Dict[int, ProcessMetrics] = {}
        self.alert_callbacks: List[Callable[[ProcessAlert], None]] = []
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        # Configurações de thresholds
        self.config = {
            'memory_threshold_mb': 1000,  # MB por processo
            'memory_growth_threshold': 50,  # MB de crescimento por minuto
            'cpu_threshold_percent': 80,   # % CPU por processo
            'system_memory_threshold': 85,  # % memória total do sistema
            'leak_detection_samples': 10,   # Amostras mínimas para detectar leak
            'leak_growth_rate': 5,         # MB/min crescimento para considerar leak
            'monitoring_interval': 3.0,    # Segundos entre verificações
        }
        
        # Lista de processos do sistema que podem usar mais recursos
        self.system_processes = {
            'svchost.exe', 'dwm.exe', 'explorer.exe', 'winlogon.exe',
            'csrss.exe', 'lsass.exe', 'services.exe', 'system',
            'registry', 'smss.exe', 'wininit.exe'
        }
        
        # Whitelist de processos confiáveis
        self.trusted_processes = {
            'chrome.exe', 'firefox.exe', 'msedge.exe',  # Browsers
            'code.exe', 'devenv.exe', 'pycharm64.exe',  # IDEs
            'photoshop.exe', 'premiere.exe',            # Creative
            'steam.exe', 'discord.exe', 'spotify.exe'   # Gaming/Social
        }
    
    def start_monitoring(self):
        """Inicia o monitoramento de processos"""
        if self.monitoring:
            return
            
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        print("🔍 Monitor de processos iniciado")
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
        print("⏹️ Monitor de processos parado")
    
    def add_alert_callback(self, callback: Callable[[ProcessAlert], None]):
        """Adiciona callback para receber alertas"""
        self.alert_callbacks.append(callback)
    
    def remove_alert_callback(self, callback: Callable[[ProcessAlert], None]):
        """Remove callback"""
        if callback in self.alert_callbacks:
            self.alert_callbacks.remove(callback)
    
    def whitelist_process(self, process_name: str):
        """Adiciona processo à whitelist"""
        self.trusted_processes.add(process_name.lower())
        
        # Marcar processos existentes como whitelisted
        for metrics in self.process_metrics.values():
            if metrics.name.lower() == process_name.lower():
                metrics.is_whitelisted = True
    
    def _monitoring_loop(self):
        """Loop principal de monitoramento"""
        while self.monitoring:
            try:
                current_time = time.time()
                current_pids = set()
                
                # Coletar dados de todos os processos
                for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent', 'io_counters']):
                    try:
                        info = proc.info
                        pid = info['pid']
                        current_pids.add(pid)
                        
                        # Obter ou criar métricas do processo
                        if pid not in self.process_metrics:
                            self.process_metrics[pid] = ProcessMetrics(
                                pid=pid,
                                name=info['name'] or 'Unknown',
                                first_seen=current_time
                            )
                        
                        metrics = self.process_metrics[pid]
                        metrics.last_seen = current_time
                        metrics.name = info['name'] or metrics.name
                        
                        # Verificar se é processo confiável
                        if metrics.name.lower() in self.trusted_processes:
                            metrics.is_whitelisted = True
                        
                        # Coletar métricas
                        if info['memory_info']:
                            memory_mb = info['memory_info'].rss / (1024**2)
                            metrics.memory_history.append({
                                'timestamp': current_time,
                                'value': memory_mb
                            })
                        
                        cpu_percent = info['cpu_percent'] or 0.0
                        metrics.cpu_history.append({
                            'timestamp': current_time,
                            'value': cpu_percent
                        })
                        
                        if info['io_counters']:
                            io_data = info['io_counters']
                            metrics.io_history.append({
                                'timestamp': current_time,
                                'read_bytes': io_data.read_bytes,
                                'write_bytes': io_data.write_bytes
                            })
                        
                        # Análise de anomalias
                        self._analyze_process(metrics)
                        
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
                
                # Remover processos que não existem mais
                dead_pids = set(self.process_metrics.keys()) - current_pids
                for pid in dead_pids:
                    del self.process_metrics[pid]
                
                # Análise do sistema geral
                self._analyze_system()
                
                time.sleep(self.config['monitoring_interval'])
                
            except Exception as e:
                print(f"❌ Erro no monitoramento: {e}")
                time.sleep(self.config['monitoring_interval'])
    
    def _analyze_process(self, metrics: ProcessMetrics):
        """Analisa um processo específico em busca de anomalias"""
        if metrics.is_whitelisted or metrics.name.lower() in self.system_processes:
            return  # Pular processos confiáveis/sistema
        
        current_time = time.time()
        
        # 1. Verificar uso alto de memória
        if metrics.memory_history:
            current_memory = metrics.memory_history[-1]['value']
            
            if current_memory > self.config['memory_threshold_mb']:
                self._create_alert(
                    AlertType.HIGH_MEMORY,
                    metrics.pid,
                    metrics.name,
                    f"Processo usando {current_memory:.1f}MB de memória",
                    "medium" if current_memory < 2000 else "high",
                    {'memory_mb': current_memory}
                )
        
        # 2. Detectar memory leaks
        if len(metrics.memory_history) >= self.config['leak_detection_samples']:
            if self._detect_memory_leak(metrics):
                growth_rate = self._calculate_memory_growth_rate(metrics)
                self._create_alert(
                    AlertType.MEMORY_LEAK,
                    metrics.pid,
                    metrics.name,
                    f"Possível memory leak detectado (crescimento: {growth_rate:.1f}MB/min)",
                    "high",
                    {'growth_rate_mb_min': growth_rate}
                )
        
        # 3. Verificar uso alto de CPU
        if metrics.cpu_history and len(metrics.cpu_history) >= 3:
            recent_cpu = [h['value'] for h in list(metrics.cpu_history)[-3:]]
            avg_cpu = statistics.mean(recent_cpu)
            
            if avg_cpu > self.config['cpu_threshold_percent']:
                self._create_alert(
                    AlertType.HIGH_CPU,
                    metrics.pid,
                    metrics.name,
                    f"Alto uso de CPU: {avg_cpu:.1f}%",
                    "medium",
                    {'cpu_percent': avg_cpu}
                )
        
        # 4. Comportamento suspeito (crescimento rápido + alta atividade)
        if self._detect_suspicious_behavior(metrics):
            self._create_alert(
                AlertType.SUSPICIOUS_BEHAVIOR,
                metrics.pid,
                metrics.name,
                "Comportamento suspeito detectado",
                "high",
                {'details': 'Crescimento anômalo de recursos'}
            )
    
    def _analyze_system(self):
        """Analisa o estado geral do sistema"""
        memory = psutil.virtual_memory()
        
        if memory.percent > self.config['system_memory_threshold']:
            # Encontrar os maiores consumidores
            top_processes = self._get_top_memory_processes(5)
            
            self._create_alert(
                AlertType.SYSTEM_OVERLOAD,
                0,  # Sistema geral
                "Sistema",
                f"Uso de memória do sistema: {memory.percent:.1f}%",
                "critical" if memory.percent > 95 else "high",
                {
                    'system_memory_percent': memory.percent,
                    'top_processes': [
                        {'name': p.name, 'memory_mb': p.memory_mb}
                        for p in top_processes
                    ]
                }
            )
    
    def _detect_memory_leak(self, metrics: ProcessMetrics) -> bool:
        """Detecta possível memory leak analisando tendência de crescimento"""
        if len(metrics.memory_history) < self.config['leak_detection_samples']:
            return False
        
        # Pegar amostras recentes
        recent_samples = list(metrics.memory_history)[-self.config['leak_detection_samples']:]
        memory_values = [s['value'] for s in recent_samples]
        
        # Verificar tendência de crescimento consistente
        growing_count = 0
        for i in range(1, len(memory_values)):
            if memory_values[i] > memory_values[i-1]:
                growing_count += 1
        
        growth_ratio = growing_count / (len(memory_values) - 1)
        
        # Verificar taxa de crescimento
        if growth_ratio > 0.7:  # 70% das amostras mostrando crescimento
            growth_rate = self._calculate_memory_growth_rate(metrics)
            return growth_rate > self.config['leak_growth_rate']
        
        return False
    
    def _calculate_memory_growth_rate(self, metrics: ProcessMetrics) -> float:
        """Calcula taxa de crescimento de memória em MB/min"""
        if len(metrics.memory_history) < 2:
            return 0.0
        
        samples = list(metrics.memory_history)
        first_sample = samples[0]
        last_sample = samples[-1]
        
        time_diff_min = (last_sample['timestamp'] - first_sample['timestamp']) / 60
        memory_diff = last_sample['value'] - first_sample['value']
        
        if time_diff_min > 0:
            return memory_diff / time_diff_min
        
        return 0.0
    
    def _detect_suspicious_behavior(self, metrics: ProcessMetrics) -> bool:
        """Detecta comportamento suspeito combinando múltiplas métricas"""
        if len(metrics.memory_history) < 5 or len(metrics.cpu_history) < 5:
            return False
        
        # Processo muito novo com crescimento rápido
        age_minutes = (time.time() - metrics.first_seen) / 60
        if age_minutes < 5:  # Processo muito novo
            growth_rate = self._calculate_memory_growth_rate(metrics)
            if growth_rate > 20:  # Crescimento muito rápido
                return True
        
        # Alto uso de CPU + crescimento de memória
        recent_cpu = [h['value'] for h in list(metrics.cpu_history)[-5:]]
        avg_cpu = statistics.mean(recent_cpu)
        
        if avg_cpu > 50:  # Alto CPU
            growth_rate = self._calculate_memory_growth_rate(metrics)
            if growth_rate > 10:  # + crescimento memória
                return True
        
        return False
    
    def _get_top_memory_processes(self, count: int) -> List:
        """Obtém os processos que mais consomem memória"""
        from .memory_manager import ProcessInfo
        
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                info = proc.info
                if info['memory_info']:
                    memory_mb = info['memory_info'].rss / (1024**2)
                    processes.append(ProcessInfo(
                        pid=info['pid'],
                        name=info['name'] or 'Unknown',
                        memory_mb=memory_mb,
                        cpu_percent=0.0,
                        memory_percent=0.0,
                        status='',
                        create_time=0.0
                    ))
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        processes.sort(key=lambda x: x.memory_mb, reverse=True)
        return processes[:count]
    
    def _create_alert(self, alert_type: AlertType, pid: int, process_name: str, 
                     message: str, severity: str, details: Dict = None):
        """Cria e dispara um alerta"""
        # Evitar spam de alertas do mesmo processo
        if pid in self.process_metrics:
            metrics = self.process_metrics[pid]
            # Limitar alertas por processo
            if metrics.alert_count > 5:
                return
            metrics.alert_count += 1
        
        alert = ProcessAlert(
            alert_type=alert_type,
            pid=pid,
            process_name=process_name,
            message=message,
            severity=severity,
            timestamp=time.time(),
            details=details or {}
        )
        
        # Notificar callbacks
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                print(f"❌ Erro em callback de alerta: {e}")
    
    def get_process_summary(self) -> Dict:
        """Obtém resumo dos processos monitorados"""
        total_processes = len(self.process_metrics)
        high_memory_count = 0
        suspicious_count = 0
        
        for metrics in self.process_metrics.values():
            if metrics.memory_history:
                current_memory = metrics.memory_history[-1]['value']
                if current_memory > self.config['memory_threshold_mb']:
                    high_memory_count += 1
            
            if len(metrics.memory_history) >= 5:
                if self._detect_memory_leak(metrics) or self._detect_suspicious_behavior(metrics):
                    suspicious_count += 1
        
        return {
            'total_processes': total_processes,
            'high_memory_processes': high_memory_count,
            'suspicious_processes': suspicious_count,
            'monitoring_active': self.monitoring
        }
    
    def update_config(self, new_config: Dict):
        """Atualiza configurações do monitor"""
        self.config.update(new_config)
        print(f"⚙️ Configurações do monitor atualizadas: {new_config}")