"""
Sistema de refresh automático inteligente de RAM
"""

import threading
import time
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import schedule

class RefreshTrigger(Enum):
    """Tipos de gatilhos para refresh automático"""
    TIMER = "timer"                    # Baseado em tempo
    MEMORY_THRESHOLD = "memory"        # Baseado em uso de memória
    PROCESS_THRESHOLD = "process"      # Baseado em processos específicos
    MEMORY_LEAK = "leak"              # Baseado em detecção de leaks
    SYSTEM_IDLE = "idle"              # Quando sistema está idle
    HYBRID = "hybrid"                 # Combinação de fatores

@dataclass
class RefreshConfig:
    """Configuração do sistema de refresh automático"""
    enabled: bool = False
    
    # Configurações de tempo
    timer_interval_minutes: int = 5
    max_refreshes_per_hour: int = 12
    min_interval_minutes: int = 2
    
    # Thresholds de memória
    memory_threshold_percent: float = 85.0
    memory_critical_percent: float = 95.0
    
    # Configurações de processos
    process_memory_threshold_mb: float = 1000.0
    max_process_memory_mb: float = 2000.0
    
    # Configurações de comportamento
    aggressive_mode: bool = False
    only_when_idle: bool = False
    respect_user_activity: bool = True
    
    # Configurações de economia
    min_memory_to_free_mb: float = 100.0  # Só executa se puder liberar pelo menos isso
    
    # Triggers ativos
    active_triggers: List[RefreshTrigger] = None
    
    def __post_init__(self):
        if self.active_triggers is None:
            self.active_triggers = [RefreshTrigger.TIMER, RefreshTrigger.MEMORY_THRESHOLD]

@dataclass
class RefreshResult:
    """Resultado de uma execução de refresh"""
    timestamp: float
    trigger: RefreshTrigger
    memory_before_mb: float
    memory_after_mb: float
    memory_freed_mb: float
    was_aggressive: bool
    execution_time_seconds: float
    success: bool
    error_message: Optional[str] = None

class AutoRefreshManager:
    """Gerenciador de refresh automático inteligente"""
    
    def __init__(self, memory_manager, notification_manager=None):
        self.memory_manager = memory_manager
        self.notification_manager = notification_manager
        self.config = RefreshConfig()
        
        # Estado interno
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None
        self.last_refresh_time = 0.0
        self.refresh_count_hour = 0
        self.current_hour = 0
        
        # Histórico
        self.refresh_history: List[RefreshResult] = []
        self.max_history = 50
        
        # Callbacks
        self.callbacks: Dict[str, List[Callable]] = {
            'before_refresh': [],
            'after_refresh': [],
            'refresh_skipped': []
        }
        
        # Estatísticas de sistema
        self.last_user_activity = time.time()
        self.system_idle_threshold = 300  # 5 minutos sem atividade
        
        # Configurar scheduler
        self.scheduler = schedule
    
    def start(self):
        """Inicia o sistema de refresh automático"""
        if self.running or not self.config.enabled:
            return
        
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        
        print("🔄 Sistema de auto-refresh iniciado")
        
        if self.notification_manager:
            self.notification_manager.notify_custom(
                "🔄 Auto-Refresh Ativo",
                f"Intervalo: {self.config.timer_interval_minutes} minutos"
            )
    
    def stop(self):
        """Para o sistema de refresh automático"""
        self.running = False
        
        if self.worker_thread:
            self.worker_thread.join(timeout=2.0)
        
        self.scheduler.clear()
        print("⏹️ Sistema de auto-refresh parado")
        
        if self.notification_manager:
            self.notification_manager.notify_custom(
                "⏹️ Auto-Refresh Parado",
                "Sistema de limpeza automática desativado"
            )
    
    def _worker_loop(self):
        """Loop principal do worker"""
        # Configurar agendamentos
        self._setup_schedules()
        
        while self.running:
            try:
                # Executar tarefas agendadas
                self.scheduler.run_pending()
                
                # Verificar triggers dinâmicos
                self._check_dynamic_triggers()
                
                time.sleep(10)  # Verificar a cada 10 segundos
                
            except Exception as e:
                print(f"❌ Erro no worker de auto-refresh: {e}")
                time.sleep(30)
    
    def _setup_schedules(self):
        """Configura agendamentos baseados na configuração"""
        self.scheduler.clear()
        
        if RefreshTrigger.TIMER in self.config.active_triggers:
            # Agendamento por tempo
            self.scheduler.every(self.config.timer_interval_minutes).minutes.do(
                self._execute_refresh, RefreshTrigger.TIMER
            )
    
    def _check_dynamic_triggers(self):
        """Verifica triggers dinâmicos"""
        current_time = time.time()
        
        # Verificar se pode executar refresh (rate limiting)
        if not self._can_execute_refresh():
            return
        
        # 1. Verificar threshold de memória
        if RefreshTrigger.MEMORY_THRESHOLD in self.config.active_triggers:
            stats = self.memory_manager.get_memory_stats()
            
            if stats.percent_used >= self.config.memory_critical_percent:
                self._execute_refresh(RefreshTrigger.MEMORY_THRESHOLD, aggressive=True)
                return
            elif stats.percent_used >= self.config.memory_threshold_percent:
                self._execute_refresh(RefreshTrigger.MEMORY_THRESHOLD)
                return
        
        # 2. Verificar processos problemáticos
        if RefreshTrigger.PROCESS_THRESHOLD in self.config.active_triggers:
            processes = self.memory_manager.get_memory_hogs(self.config.process_memory_threshold_mb)
            
            if processes:
                # Verificar se algum processo está usando memória crítica
                critical_processes = [p for p in processes if p.memory_mb > self.config.max_process_memory_mb]
                
                if critical_processes:
                    self._execute_refresh(RefreshTrigger.PROCESS_THRESHOLD, aggressive=True)
                    return
                elif len(processes) >= 3:  # Múltiplos processos problemáticos
                    self._execute_refresh(RefreshTrigger.PROCESS_THRESHOLD)
                    return
        
        # 3. Verificar memory leaks
        if RefreshTrigger.MEMORY_LEAK in self.config.active_triggers:
            leaks = self.memory_manager.detect_memory_leaks()
            
            if leaks:
                self._execute_refresh(RefreshTrigger.MEMORY_LEAK)
                return
        
        # 4. Verificar sistema idle
        if RefreshTrigger.SYSTEM_IDLE in self.config.active_triggers:
            if self._is_system_idle() and self.config.only_when_idle:
                stats = self.memory_manager.get_memory_stats()
                if stats.percent_used > 70:  # Só se tiver uso significativo
                    self._execute_refresh(RefreshTrigger.SYSTEM_IDLE)
                    return
    
    def _can_execute_refresh(self) -> bool:
        """Verifica se pode executar refresh baseado em rate limiting"""
        current_time = time.time()
        current_hour = int(current_time / 3600)
        
        # Reset contador por hora
        if current_hour != self.current_hour:
            self.current_hour = current_hour
            self.refresh_count_hour = 0
        
        # Verificar limite por hora
        if self.refresh_count_hour >= self.config.max_refreshes_per_hour:
            return False
        
        # Verificar intervalo mínimo
        min_interval_seconds = self.config.min_interval_minutes * 60
        if current_time - self.last_refresh_time < min_interval_seconds:
            return False
        
        # Verificar atividade do usuário se configurado
        if self.config.respect_user_activity and not self._is_system_idle():
            # Não executar se usuário está ativo, exceto em casos críticos
            stats = self.memory_manager.get_memory_stats()
            if stats.percent_used < self.config.memory_critical_percent:
                return False
        
        return True
    
    def _execute_refresh(self, trigger: RefreshTrigger, aggressive: bool = None):
        """Executa refresh com logging e controle"""
        if not self.running:
            return
        
        start_time = time.time()
        
        # Determinar se deve ser agressivo
        if aggressive is None:
            aggressive = self.config.aggressive_mode
        
        # Obter estatísticas antes
        stats_before = self.memory_manager.get_memory_stats()
        
        # Notificar callbacks
        self._notify_callbacks('before_refresh', {
            'trigger': trigger,
            'aggressive': aggressive,
            'memory_before': stats_before
        })
        
        try:
            print(f"🔄 Executando auto-refresh (trigger: {trigger.value})")
            
            # Executar refresh
            result = self.memory_manager.refresh_ram(aggressive=aggressive)
            
            # Calcular tempo de execução
            execution_time = time.time() - start_time
            
            # Criar resultado
            refresh_result = RefreshResult(
                timestamp=start_time,
                trigger=trigger,
                memory_before_mb=stats_before.used_mb,
                memory_after_mb=result.get('memory_after_mb', 0),
                memory_freed_mb=result.get('memory_freed_mb', 0),
                was_aggressive=aggressive,
                execution_time_seconds=execution_time,
                success=True
            )
            
            # Adicionar ao histórico
            self._add_to_history(refresh_result)
            
            # Atualizar contadores
            self.last_refresh_time = start_time
            self.refresh_count_hour += 1
            
            # Log do resultado
            freed_mb = refresh_result.memory_freed_mb
            print(f"✅ Auto-refresh concluído: {freed_mb:.1f}MB liberados")
            
            # Notificar se liberou memória significativa
            if freed_mb >= self.config.min_memory_to_free_mb and self.notification_manager:
                self.notification_manager.notify_cleanup_result(result)
            
            # Notificar callbacks
            self._notify_callbacks('after_refresh', refresh_result)
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = str(e)
            
            print(f"❌ Erro no auto-refresh: {error_msg}")
            
            # Criar resultado de erro
            refresh_result = RefreshResult(
                timestamp=start_time,
                trigger=trigger,
                memory_before_mb=stats_before.used_mb,
                memory_after_mb=stats_before.used_mb,
                memory_freed_mb=0,
                was_aggressive=aggressive,
                execution_time_seconds=execution_time,
                success=False,
                error_message=error_msg
            )
            
            self._add_to_history(refresh_result)
    
    def _is_system_idle(self) -> bool:
        """Verifica se o sistema está idle"""
        # Implementação básica - pode ser melhorada com detecção real de atividade
        current_time = time.time()
        return (current_time - self.last_user_activity) > self.system_idle_threshold
    
    def _add_to_history(self, result: RefreshResult):
        """Adiciona resultado ao histórico"""
        self.refresh_history.append(result)
        
        # Manter tamanho do histórico
        if len(self.refresh_history) > self.max_history:
            self.refresh_history = self.refresh_history[-self.max_history:]
    
    def add_callback(self, event_type: str, callback: Callable):
        """Adiciona callback para eventos"""
        if event_type in self.callbacks:
            self.callbacks[event_type].append(callback)
    
    def remove_callback(self, event_type: str, callback: Callable):
        """Remove callback"""
        if event_type in self.callbacks and callback in self.callbacks[event_type]:
            self.callbacks[event_type].remove(callback)
    
    def _notify_callbacks(self, event_type: str, data):
        """Notifica callbacks"""
        for callback in self.callbacks.get(event_type, []):
            try:
                callback(data)
            except Exception as e:
                print(f"❌ Erro em callback {event_type}: {e}")
    
    def force_refresh(self, aggressive: bool = False):
        """Força execução de refresh imediato"""
        if not self.running:
            print("❌ Auto-refresh não está ativo")
            return
        
        # Ignorar rate limiting para refresh forçado
        old_last_refresh = self.last_refresh_time
        self.last_refresh_time = 0
        
        try:
            self._execute_refresh(RefreshTrigger.TIMER, aggressive=aggressive)
        finally:
            # Restaurar timestamp se falhou
            if self.last_refresh_time == 0:
                self.last_refresh_time = old_last_refresh
    
    def update_config(self, new_config: Dict):
        """Atualiza configuração"""
        for key, value in new_config.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        # Reconfigurar agendamentos se estiver rodando
        if self.running:
            self._setup_schedules()
        
        print(f"⚙️ Configurações de auto-refresh atualizadas: {new_config}")
    
    def get_stats(self) -> Dict:
        """Obtém estatísticas do auto-refresh"""
        if not self.refresh_history:
            return {
                'total_refreshes': 0,
                'total_memory_freed_mb': 0,
                'average_memory_freed_mb': 0,
                'success_rate': 0,
                'enabled': self.config.enabled,
                'running': self.running
            }
        
        successful_refreshes = [r for r in self.refresh_history if r.success]
        total_freed = sum(r.memory_freed_mb for r in successful_refreshes)
        
        return {
            'total_refreshes': len(self.refresh_history),
            'successful_refreshes': len(successful_refreshes),
            'total_memory_freed_mb': total_freed,
            'average_memory_freed_mb': total_freed / len(successful_refreshes) if successful_refreshes else 0,
            'success_rate': len(successful_refreshes) / len(self.refresh_history) * 100,
            'refreshes_this_hour': self.refresh_count_hour,
            'enabled': self.config.enabled,
            'running': self.running,
            'last_refresh': self.last_refresh_time
        }
    
    def get_recent_history(self, count: int = 10) -> List[RefreshResult]:
        """Obtém histórico recente"""
        return self.refresh_history[-count:] if self.refresh_history else []
    
    def clear_history(self):
        """Limpa histórico"""
        self.refresh_history.clear()
        print("🗑️ Histórico de auto-refresh limpo")
    
    def update_user_activity(self):
        """Atualiza timestamp da última atividade do usuário"""
        self.last_user_activity = time.time()