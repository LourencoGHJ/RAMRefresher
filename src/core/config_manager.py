"""
Gerenciador de configurações do RAMRefresher
"""

import json
import os
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
import configparser
from dataclasses import dataclass, asdict
import threading

@dataclass
class AppConfig:
    """Configuração principal da aplicação"""
    # Interface
    theme: str = "dark"
    minimize_to_tray: bool = True
    start_minimized: bool = False
    show_splash: bool = True
    auto_start: bool = False
    
    # Monitoramento
    monitoring_enabled: bool = True
    monitoring_interval: float = 5.0
    
    # Thresholds de memória
    memory_warning_threshold: float = 80.0
    memory_critical_threshold: float = 90.0
    process_memory_threshold: float = 500.0
    
    # Auto-refresh
    auto_refresh_enabled: bool = False
    auto_refresh_interval: int = 300  # 5 minutos
    auto_refresh_aggressive: bool = False
    auto_refresh_only_idle: bool = True
    auto_refresh_max_per_hour: int = 12
    
    # Notificações
    notifications_enabled: bool = True
    notification_sound: bool = False
    notification_timeout: int = 10
    show_memory_alerts: bool = True
    show_process_alerts: bool = True
    show_cleanup_results: bool = True
    min_notification_interval: float = 30.0
    
    # Processo de monitoramento
    detect_memory_leaks: bool = True
    leak_detection_samples: int = 10
    leak_growth_rate_threshold: float = 5.0
    whitelist_system_processes: bool = True
    
    # Limpeza
    aggressive_cleanup_default: bool = False
    min_memory_to_free: float = 50.0
    
    # Avançado
    debug_mode: bool = False
    log_level: str = "INFO"
    max_log_size_mb: float = 10.0

class ConfigManager:
    """Gerenciador de configurações com persistência"""
    
    def __init__(self, app_name: str = "RAMRefresher"):
        self.app_name = app_name
        self.config = AppConfig()
        self.config_lock = threading.Lock()
        
        # Determinar diretório de configuração
        self.config_dir = self._get_config_directory()
        self.config_file = self.config_dir / "config.json"
        self.ini_file = self.config_dir / "settings.ini"
        
        # Criar diretório se não existir
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Carregar configurações
        self.load_config()
    
    def _get_config_directory(self) -> Path:
        """Obtém diretório de configuração baseado no OS"""
        if os.name == 'nt':  # Windows
            config_dir = Path(os.environ.get('APPDATA', '')) / self.app_name
        else:  # Linux/Mac
            config_dir = Path.home() / f'.{self.app_name.lower()}'
        
        return config_dir
    
    def load_config(self):
        """Carrega configurações do arquivo"""
        with self.config_lock:
            # Tentar carregar JSON primeiro (formato principal)
            if self.config_file.exists():
                try:
                    with open(self.config_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self._update_config_from_dict(data)
                    print(f"✅ Configurações carregadas de {self.config_file}")
                    return
                except Exception as e:
                    print(f"❌ Erro ao carregar JSON: {e}")
            
            # Fallback para INI se JSON não existir
            if self.ini_file.exists():
                try:
                    self._load_from_ini()
                    print(f"✅ Configurações carregadas de {self.ini_file}")
                    # Migrar para JSON
                    self.save_config()
                    return
                except Exception as e:
                    print(f"❌ Erro ao carregar INI: {e}")
            
            # Usar configurações padrão
            print("ℹ️ Usando configurações padrão")
            self.save_config()
    
    def save_config(self):
        """Salva configurações no arquivo"""
        with self.config_lock:
            try:
                # Salvar como JSON (formato principal)
                config_dict = asdict(self.config)
                
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(config_dict, f, indent=2, ensure_ascii=False)
                
                # Também salvar como INI para compatibilidade
                self._save_to_ini()
                
                print(f"✅ Configurações salvas em {self.config_file}")
                
            except Exception as e:
                print(f"❌ Erro ao salvar configurações: {e}")
    
    def _load_from_ini(self):
        """Carrega configurações do arquivo INI"""
        parser = configparser.ConfigParser()
        parser.read(self.ini_file)
        
        # Interface
        if 'Interface' in parser:
            section = parser['Interface']
            self.config.theme = section.get('theme', self.config.theme)
            self.config.minimize_to_tray = section.getboolean('minimize_to_tray', self.config.minimize_to_tray)
            self.config.start_minimized = section.getboolean('start_minimized', self.config.start_minimized)
            self.config.show_splash = section.getboolean('show_splash', self.config.show_splash)
            self.config.auto_start = section.getboolean('auto_start', self.config.auto_start)
        
        # Monitoramento
        if 'Monitoring' in parser:
            section = parser['Monitoring']
            self.config.monitoring_enabled = section.getboolean('enabled', self.config.monitoring_enabled)
            self.config.monitoring_interval = section.getfloat('interval', self.config.monitoring_interval)
            self.config.memory_warning_threshold = section.getfloat('memory_warning_threshold', self.config.memory_warning_threshold)
            self.config.memory_critical_threshold = section.getfloat('memory_critical_threshold', self.config.memory_critical_threshold)
            self.config.process_memory_threshold = section.getfloat('process_memory_threshold', self.config.process_memory_threshold)
        
        # Auto-refresh
        if 'AutoRefresh' in parser:
            section = parser['AutoRefresh']
            self.config.auto_refresh_enabled = section.getboolean('enabled', self.config.auto_refresh_enabled)
            self.config.auto_refresh_interval = section.getint('interval', self.config.auto_refresh_interval)
            self.config.auto_refresh_aggressive = section.getboolean('aggressive', self.config.auto_refresh_aggressive)
            self.config.auto_refresh_only_idle = section.getboolean('only_idle', self.config.auto_refresh_only_idle)
        
        # Notificações
        if 'Notifications' in parser:
            section = parser['Notifications']
            self.config.notifications_enabled = section.getboolean('enabled', self.config.notifications_enabled)
            self.config.notification_sound = section.getboolean('sound', self.config.notification_sound)
            self.config.notification_timeout = section.getint('timeout', self.config.notification_timeout)
            self.config.show_memory_alerts = section.getboolean('show_memory_alerts', self.config.show_memory_alerts)
            self.config.show_process_alerts = section.getboolean('show_process_alerts', self.config.show_process_alerts)
    
    def _save_to_ini(self):
        """Salva configurações no arquivo INI"""
        parser = configparser.ConfigParser()
        
        # Interface
        parser['Interface'] = {
            'theme': self.config.theme,
            'minimize_to_tray': str(self.config.minimize_to_tray),
            'start_minimized': str(self.config.start_minimized),
            'show_splash': str(self.config.show_splash),
            'auto_start': str(self.config.auto_start)
        }
        
        # Monitoramento
        parser['Monitoring'] = {
            'enabled': str(self.config.monitoring_enabled),
            'interval': str(self.config.monitoring_interval),
            'memory_warning_threshold': str(self.config.memory_warning_threshold),
            'memory_critical_threshold': str(self.config.memory_critical_threshold),
            'process_memory_threshold': str(self.config.process_memory_threshold)
        }
        
        # Auto-refresh
        parser['AutoRefresh'] = {
            'enabled': str(self.config.auto_refresh_enabled),
            'interval': str(self.config.auto_refresh_interval),
            'aggressive': str(self.config.auto_refresh_aggressive),
            'only_idle': str(self.config.auto_refresh_only_idle),
            'max_per_hour': str(self.config.auto_refresh_max_per_hour)
        }
        
        # Notificações
        parser['Notifications'] = {
            'enabled': str(self.config.notifications_enabled),
            'sound': str(self.config.notification_sound),
            'timeout': str(self.config.notification_timeout),
            'show_memory_alerts': str(self.config.show_memory_alerts),
            'show_process_alerts': str(self.config.show_process_alerts),
            'show_cleanup_results': str(self.config.show_cleanup_results),
            'min_interval': str(self.config.min_notification_interval)
        }
        
        # Processo
        parser['ProcessMonitoring'] = {
            'detect_memory_leaks': str(self.config.detect_memory_leaks),
            'leak_detection_samples': str(self.config.leak_detection_samples),
            'leak_growth_rate_threshold': str(self.config.leak_growth_rate_threshold),
            'whitelist_system_processes': str(self.config.whitelist_system_processes)
        }
        
        # Limpeza
        parser['Cleanup'] = {
            'aggressive_default': str(self.config.aggressive_cleanup_default),
            'min_memory_to_free': str(self.config.min_memory_to_free)
        }
        
        # Avançado
        parser['Advanced'] = {
            'debug_mode': str(self.config.debug_mode),
            'log_level': self.config.log_level,
            'max_log_size_mb': str(self.config.max_log_size_mb)
        }
        
        with open(self.ini_file, 'w') as f:
            parser.write(f)
    
    def _update_config_from_dict(self, data: Dict[str, Any]):
        """Atualiza configuração a partir de dicionário"""
        for key, value in data.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtém valor de configuração"""
        return getattr(self.config, key, default)
    
    def set(self, key: str, value: Any, save: bool = True):
        """Define valor de configuração"""
        with self.config_lock:
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                if save:
                    self.save_config()
            else:
                raise KeyError(f"Configuração '{key}' não existe")
    
    def update(self, updates: Dict[str, Any], save: bool = True):
        """Atualiza múltiplas configurações"""
        with self.config_lock:
            for key, value in updates.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                else:
                    print(f"⚠️ Configuração '{key}' ignorada (não existe)")
            
            if save:
                self.save_config()
    
    def reset_to_defaults(self):
        """Reseta configurações para padrão"""
        with self.config_lock:
            self.config = AppConfig()
            self.save_config()
            print("🔄 Configurações resetadas para padrão")
    
    def export_config(self, file_path: str):
        """Exporta configurações para arquivo"""
        try:
            config_dict = asdict(self.config)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Configurações exportadas para {file_path}")
            
        except Exception as e:
            print(f"❌ Erro ao exportar configurações: {e}")
            raise
    
    def import_config(self, file_path: str):
        """Importa configurações de arquivo"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validar dados antes de aplicar
            valid_keys = set(asdict(AppConfig()).keys())
            invalid_keys = set(data.keys()) - valid_keys
            
            if invalid_keys:
                print(f"⚠️ Chaves inválidas ignoradas: {invalid_keys}")
                data = {k: v for k, v in data.items() if k in valid_keys}
            
            self._update_config_from_dict(data)
            self.save_config()
            
            print(f"✅ Configurações importadas de {file_path}")
            
        except Exception as e:
            print(f"❌ Erro ao importar configurações: {e}")
            raise
    
    def get_config_dict(self) -> Dict[str, Any]:
        """Obtém configurações como dicionário"""
        return asdict(self.config)
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Obtém resumo das configurações principais"""
        return {
            'monitoring_enabled': self.config.monitoring_enabled,
            'auto_refresh_enabled': self.config.auto_refresh_enabled,
            'notifications_enabled': self.config.notifications_enabled,
            'memory_warning_threshold': self.config.memory_warning_threshold,
            'auto_refresh_interval': self.config.auto_refresh_interval,
            'theme': self.config.theme,
            'minimize_to_tray': self.config.minimize_to_tray
        }
    
    def validate_config(self) -> List[str]:
        """Valida configurações e retorna lista de problemas"""
        issues = []
        
        # Validar thresholds
        if self.config.memory_warning_threshold >= self.config.memory_critical_threshold:
            issues.append("Threshold de aviso deve ser menor que o crítico")
        
        if self.config.memory_warning_threshold < 50 or self.config.memory_warning_threshold > 95:
            issues.append("Threshold de aviso deve estar entre 50% e 95%")
        
        if self.config.memory_critical_threshold < 80 or self.config.memory_critical_threshold > 99:
            issues.append("Threshold crítico deve estar entre 80% e 99%")
        
        # Validar intervalos
        if self.config.auto_refresh_interval < 60:
            issues.append("Intervalo de auto-refresh deve ser pelo menos 60 segundos")
        
        if self.config.monitoring_interval < 1:
            issues.append("Intervalo de monitoramento deve ser pelo menos 1 segundo")
        
        # Validar notificações
        if self.config.notification_timeout < 1 or self.config.notification_timeout > 60:
            issues.append("Timeout de notificação deve estar entre 1 e 60 segundos")
        
        if self.config.min_notification_interval < 5:
            issues.append("Intervalo mínimo de notificação deve ser pelo menos 5 segundos")
        
        # Validar auto-refresh
        if self.config.auto_refresh_max_per_hour < 1 or self.config.auto_refresh_max_per_hour > 60:
            issues.append("Máximo de refreshes por hora deve estar entre 1 e 60")
        
        return issues
    
    def fix_invalid_config(self):
        """Corrige configurações inválidas"""
        issues = self.validate_config()
        
        if not issues:
            return
        
        print(f"🔧 Corrigindo {len(issues)} problemas de configuração...")
        
        # Corrigir thresholds
        if self.config.memory_warning_threshold >= self.config.memory_critical_threshold:
            self.config.memory_warning_threshold = self.config.memory_critical_threshold - 10
        
        if self.config.memory_warning_threshold < 50:
            self.config.memory_warning_threshold = 50
        elif self.config.memory_warning_threshold > 95:
            self.config.memory_warning_threshold = 95
        
        if self.config.memory_critical_threshold < 80:
            self.config.memory_critical_threshold = 80
        elif self.config.memory_critical_threshold > 99:
            self.config.memory_critical_threshold = 99
        
        # Corrigir intervalos
        if self.config.auto_refresh_interval < 60:
            self.config.auto_refresh_interval = 300  # 5 minutos
        
        if self.config.monitoring_interval < 1:
            self.config.monitoring_interval = 5.0
        
        # Corrigir notificações
        if self.config.notification_timeout < 1:
            self.config.notification_timeout = 5
        elif self.config.notification_timeout > 60:
            self.config.notification_timeout = 30
        
        if self.config.min_notification_interval < 5:
            self.config.min_notification_interval = 30.0
        
        # Corrigir auto-refresh
        if self.config.auto_refresh_max_per_hour < 1:
            self.config.auto_refresh_max_per_hour = 6
        elif self.config.auto_refresh_max_per_hour > 60:
            self.config.auto_refresh_max_per_hour = 12
        
        self.save_config()
        print("✅ Configurações corrigidas e salvas")
    
    def get_config_file_path(self) -> str:
        """Obtém caminho do arquivo de configuração"""
        return str(self.config_file)
    
    def backup_config(self, backup_path: Optional[str] = None) -> str:
        """Cria backup das configurações"""
        if backup_path is None:
            timestamp = int(time.time())
            backup_path = str(self.config_dir / f"config_backup_{timestamp}.json")
        
        self.export_config(backup_path)
        return backup_path