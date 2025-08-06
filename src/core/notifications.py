"""
Sistema de notificações inteligente para alertas de memória e processos
"""

import time
import threading
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import queue
from plyer import notification
from collections import defaultdict

class NotificationType(Enum):
    """Tipos de notificações"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    SUCCESS = "success"

@dataclass
class NotificationConfig:
    """Configuração de notificações"""
    enabled: bool = True
    show_memory_alerts: bool = True
    show_process_alerts: bool = True
    show_cleanup_results: bool = True
    show_system_alerts: bool = True
    
    # Configurações de throttling
    min_interval_seconds: float = 30.0  # Intervalo mínimo entre notificações similares
    max_notifications_per_hour: int = 20
    
    # Configurações visuais
    timeout_seconds: int = 10
    show_toast: bool = True
    play_sound: bool = False

@dataclass
class Notification:
    """Estrutura de uma notificação"""
    title: str
    message: str
    notification_type: NotificationType
    timestamp: float = field(default_factory=time.time)
    source: str = "RAMRefresher"
    action_callback: Optional[Callable] = None
    details: Dict = field(default_factory=dict)

class NotificationManager:
    """Gerenciador inteligente de notificações"""
    
    def __init__(self):
        self.config = NotificationConfig()
        self.notification_queue = queue.Queue()
        self.notification_history: List[Notification] = []
        self.last_notification_times = defaultdict(float)
        self.hourly_counts = defaultdict(int)
        
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None
        
        # Templates de mensagens
        self.message_templates = {
            'memory_high': {
                'title': '⚠️ Memória RAM Alta',
                'message': 'Uso de memória: {percent:.1f}% ({used_gb:.1f}GB de {total_gb:.1f}GB)'
            },
            'memory_critical': {
                'title': '🚨 Memória RAM Crítica',
                'message': 'Memória quase esgotada: {percent:.1f}%! Considere fechar alguns programas.'
            },
            'process_high_memory': {
                'title': '📊 Processo Consumindo Muita Memória',
                'message': '{process_name} está usando {memory_mb:.1f}MB de memória'
            },
            'memory_leak_detected': {
                'title': '🔍 Possível Memory Leak',
                'message': '{process_name} pode ter vazamento de memória (crescimento: {growth_rate:.1f}MB/min)'
            },
            'cleanup_success': {
                'title': '✅ Limpeza de RAM Concluída',
                'message': 'Liberados {freed_mb:.1f}MB. Uso atual: {current_percent:.1f}%'
            },
            'cleanup_minimal': {
                'title': 'ℹ️ Limpeza de RAM',
                'message': 'Pouca memória foi liberada. Sistema já otimizado.'
            },
            'system_overload': {
                'title': '🔥 Sistema Sobrecarregado',
                'message': 'Múltiplos processos consumindo recursos. Considere reiniciar alguns programas.'
            },
            'suspicious_process': {
                'title': '🛡️ Processo Suspeito',
                'message': '{process_name} apresenta comportamento anômalo'
            }
        }
    
    def start(self):
        """Inicia o sistema de notificações"""
        if self.running:
            return
            
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        print("📢 Sistema de notificações iniciado")
    
    def stop(self):
        """Para o sistema de notificações"""
        self.running = False
        if self.worker_thread:
            # Adicionar notificação de parada para acordar o worker
            self.notification_queue.put(None)
            self.worker_thread.join(timeout=2.0)
        print("🔇 Sistema de notificações parado")
    
    def notify_memory_alert(self, memory_stats):
        """Notifica sobre alertas de memória"""
        if not self.config.show_memory_alerts:
            return
            
        percent = memory_stats.percent_used
        used_gb = memory_stats.used_mb / 1024
        total_gb = memory_stats.total_mb / 1024
        
        if percent >= 95:
            template = self.message_templates['memory_critical']
            notification_type = NotificationType.ERROR
        elif percent >= 85:
            template = self.message_templates['memory_high']
            notification_type = NotificationType.WARNING
        else:
            return  # Não notificar para uso normal
        
        # Throttling - evitar spam de notificações de memória
        throttle_key = f"memory_alert_{int(percent/5)*5}"  # Agrupa por faixas de 5%
        if not self._should_notify(throttle_key):
            return
        
        notification = Notification(
            title=template['title'],
            message=template['message'].format(
                percent=percent,
                used_gb=used_gb,
                total_gb=total_gb
            ),
            notification_type=notification_type,
            details={
                'memory_percent': percent,
                'memory_used_gb': used_gb,
                'memory_total_gb': total_gb
            }
        )
        
        self._queue_notification(notification)
    
    def notify_process_alert(self, process_list):
        """Notifica sobre processos problemáticos"""
        if not self.config.show_process_alerts or not process_list:
            return
        
        # Pegar o processo mais problemático
        top_process = max(process_list, key=lambda p: p.memory_mb)
        
        # Determinar tipo de alerta baseado na memória
        if top_process.memory_mb > 2000:  # > 2GB
            template = self.message_templates['process_high_memory']
            notification_type = NotificationType.WARNING
        elif top_process.memory_mb > 1000:  # > 1GB
            template = self.message_templates['process_high_memory']
            notification_type = NotificationType.INFO
        else:
            return
        
        throttle_key = f"process_{top_process.name}_{int(top_process.memory_mb/100)*100}"
        if not self._should_notify(throttle_key):
            return
        
        notification = Notification(
            title=template['title'],
            message=template['message'].format(
                process_name=top_process.name,
                memory_mb=top_process.memory_mb
            ),
            notification_type=notification_type,
            details={
                'process_name': top_process.name,
                'process_pid': top_process.pid,
                'memory_mb': top_process.memory_mb
            }
        )
        
        self._queue_notification(notification)
    
    def notify_memory_leak(self, process_name: str, growth_rate: float):
        """Notifica sobre possível memory leak"""
        if not self.config.show_process_alerts:
            return
        
        throttle_key = f"leak_{process_name}"
        if not self._should_notify(throttle_key, min_interval=300):  # 5 minutos
            return
        
        template = self.message_templates['memory_leak_detected']
        notification = Notification(
            title=template['title'],
            message=template['message'].format(
                process_name=process_name,
                growth_rate=growth_rate
            ),
            notification_type=NotificationType.WARNING,
            details={
                'process_name': process_name,
                'growth_rate': growth_rate
            }
        )
        
        self._queue_notification(notification)
    
    def notify_cleanup_result(self, cleanup_stats: Dict):
        """Notifica sobre resultado da limpeza de RAM"""
        if not self.config.show_cleanup_results:
            return
        
        freed_mb = cleanup_stats.get('memory_freed_mb', 0)
        current_percent = cleanup_stats.get('percent_after', 0)
        
        if freed_mb > 50:  # Limpeza significativa
            template = self.message_templates['cleanup_success']
            notification_type = NotificationType.SUCCESS
        elif freed_mb > 10:  # Limpeza moderada
            template = self.message_templates['cleanup_success']
            notification_type = NotificationType.INFO
        else:  # Pouca limpeza
            template = self.message_templates['cleanup_minimal']
            notification_type = NotificationType.INFO
        
        notification = Notification(
            title=template['title'],
            message=template['message'].format(
                freed_mb=freed_mb,
                current_percent=current_percent
            ),
            notification_type=notification_type,
            details=cleanup_stats
        )
        
        self._queue_notification(notification)
    
    def notify_system_overload(self, top_processes: List):
        """Notifica sobre sobrecarga do sistema"""
        if not self.config.show_system_alerts:
            return
        
        throttle_key = "system_overload"
        if not self._should_notify(throttle_key, min_interval=600):  # 10 minutos
            return
        
        template = self.message_templates['system_overload']
        notification = Notification(
            title=template['title'],
            message=template['message'],
            notification_type=NotificationType.ERROR,
            details={
                'top_processes': [
                    {'name': p.get('name', 'Unknown'), 'memory_mb': p.get('memory_mb', 0)}
                    for p in top_processes[:3]  # Top 3
                ]
            }
        )
        
        self._queue_notification(notification)
    
    def notify_suspicious_process(self, process_name: str, details: str = ""):
        """Notifica sobre processo suspeito"""
        if not self.config.show_process_alerts:
            return
        
        throttle_key = f"suspicious_{process_name}"
        if not self._should_notify(throttle_key, min_interval=900):  # 15 minutos
            return
        
        template = self.message_templates['suspicious_process']
        notification = Notification(
            title=template['title'],
            message=template['message'].format(process_name=process_name),
            notification_type=NotificationType.WARNING,
            details={
                'process_name': process_name,
                'details': details
            }
        )
        
        self._queue_notification(notification)
    
    def notify_custom(self, title: str, message: str, notification_type: NotificationType = NotificationType.INFO):
        """Cria notificação customizada"""
        notification = Notification(
            title=title,
            message=message,
            notification_type=notification_type
        )
        
        self._queue_notification(notification)
    
    def _queue_notification(self, notification: Notification):
        """Adiciona notificação à fila"""
        if not self.config.enabled:
            return
            
        # Verificar limite por hora
        current_hour = int(time.time() / 3600)
        if self.hourly_counts[current_hour] >= self.config.max_notifications_per_hour:
            return
        
        self.notification_queue.put(notification)
        self.hourly_counts[current_hour] += 1
    
    def _should_notify(self, throttle_key: str, min_interval: Optional[float] = None) -> bool:
        """Verifica se deve notificar baseado no throttling"""
        min_interval = min_interval or self.config.min_interval_seconds
        current_time = time.time()
        last_time = self.last_notification_times.get(throttle_key, 0)
        
        if current_time - last_time >= min_interval:
            self.last_notification_times[throttle_key] = current_time
            return True
        
        return False
    
    def _worker_loop(self):
        """Loop principal do worker de notificações"""
        while self.running:
            try:
                # Aguardar notificação na fila
                notification = self.notification_queue.get(timeout=1.0)
                
                if notification is None:  # Sinal de parada
                    break
                
                # Mostrar notificação
                self._show_notification(notification)
                
                # Adicionar ao histórico
                self.notification_history.append(notification)
                
                # Limitar histórico a 100 notificações
                if len(self.notification_history) > 100:
                    self.notification_history = self.notification_history[-100:]
                
                self.notification_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Erro no worker de notificações: {e}")
    
    def _show_notification(self, notif: Notification):
        """Mostra a notificação usando plyer"""
        if not self.config.show_toast:
            return
        
        try:
            # Mapear tipo para ícone
            icon_map = {
                NotificationType.INFO: None,
                NotificationType.SUCCESS: None,
                NotificationType.WARNING: None,
                NotificationType.ERROR: None
            }
            
            notification.notify(
                title=notif.title,
                message=notif.message,
                app_name="RAMRefresher",
                timeout=self.config.timeout_seconds,
                app_icon=icon_map.get(notif.notification_type)
            )
            
            print(f"📢 {notif.title}: {notif.message}")
            
        except Exception as e:
            print(f"❌ Erro ao mostrar notificação: {e}")
            # Fallback para print
            print(f"📢 {notif.title}: {notif.message}")
    
    def get_recent_notifications(self, count: int = 10) -> List[Notification]:
        """Obtém notificações recentes"""
        return self.notification_history[-count:] if self.notification_history else []
    
    def clear_history(self):
        """Limpa histórico de notificações"""
        self.notification_history.clear()
        self.last_notification_times.clear()
        print("🗑️ Histórico de notificações limpo")
    
    def update_config(self, new_config: Dict):
        """Atualiza configurações de notificações"""
        for key, value in new_config.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        
        print(f"⚙️ Configurações de notificações atualizadas: {new_config}")
    
    def get_stats(self) -> Dict:
        """Obtém estatísticas de notificações"""
        current_hour = int(time.time() / 3600)
        
        return {
            'total_notifications': len(self.notification_history),
            'notifications_this_hour': self.hourly_counts.get(current_hour, 0),
            'enabled': self.config.enabled,
            'recent_count': len(self.get_recent_notifications(10))
        }