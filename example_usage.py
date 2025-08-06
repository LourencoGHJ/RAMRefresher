#!/usr/bin/env python3
"""
Exemplo de uso das funcionalidades do RAMRefresher
"""

import sys
import time
from pathlib import Path

# Adicionar src ao path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core.memory_manager import MemoryManager
from src.core.process_monitor import ProcessMonitor
from src.core.notifications import NotificationManager
from src.core.auto_refresh import AutoRefreshManager
from src.core.config_manager import ConfigManager

def demonstrate_memory_analysis():
    """Demonstra análise de memória"""
    print("🔍 === ANÁLISE DE MEMÓRIA ===")
    
    memory_manager = MemoryManager()
    
    # Obter estatísticas atuais
    stats = memory_manager.get_memory_stats()
    print(f"Memória Total: {stats.total_mb/1024:.1f} GB")
    print(f"Memória Usada: {stats.used_mb/1024:.1f} GB ({stats.percent_used:.1f}%)")
    print(f"Memória Livre: {stats.free_mb/1024:.1f} GB")
    print(f"Memória Disponível: {stats.available_mb/1024:.1f} GB")
    
    # Top 5 processos por memória
    print(f"\n📊 Top 5 Processos (Memória):")
    processes = memory_manager.get_process_list()[:5]
    for i, proc in enumerate(processes, 1):
        print(f"{i}. {proc.name}: {proc.memory_mb:.1f} MB (PID: {proc.pid})")
    
    # Detectar possíveis memory leaks
    print(f"\n🔍 Detectando Memory Leaks...")
    leaks = memory_manager.detect_memory_leaks()
    if leaks:
        print(f"⚠️ {len(leaks)} processos suspeitos encontrados:")
        for proc in leaks:
            print(f"  - {proc.name}: {proc.memory_mb:.1f} MB")
    else:
        print("✅ Nenhum memory leak detectado")
    
    # Identificar processos que consomem muita memória
    hogs = memory_manager.get_memory_hogs(500)  # > 500MB
    if hogs:
        print(f"\n🐷 {len(hogs)} processos usando > 500MB:")
        for proc in hogs[:3]:  # Top 3
            print(f"  - {proc.name}: {proc.memory_mb:.1f} MB")

def demonstrate_memory_cleanup():
    """Demonstra limpeza de memória"""
    print(f"\n🧹 === LIMPEZA DE MEMÓRIA ===")
    
    memory_manager = MemoryManager()
    
    # Estatísticas antes
    stats_before = memory_manager.get_memory_stats()
    print(f"Antes: {stats_before.used_mb/1024:.1f} GB ({stats_before.percent_used:.1f}%)")
    
    # Executar limpeza normal
    print("🔄 Executando limpeza normal...")
    result = memory_manager.refresh_ram(aggressive=False)
    
    print(f"✅ Limpeza concluída!")
    print(f"Memória liberada: {result['memory_freed_mb']:.1f} MB")
    print(f"Objetos coletados (GC): {result['gc_objects_collected']}")
    print(f"Depois: {result['memory_after_mb']/1024:.1f} GB ({result['percent_after']:.1f}%)")
    
    if result['memory_freed_mb'] < 10:
        print("ℹ️ Pouca memória liberada - sistema já estava otimizado")

def demonstrate_process_monitoring():
    """Demonstra monitoramento de processos"""
    print(f"\n👁️ === MONITORAMENTO DE PROCESSOS ===")
    
    monitor = ProcessMonitor()
    
    # Callback para alertas
    def on_alert(alert):
        print(f"🚨 ALERTA: {alert.message} (PID: {alert.pid})")
    
    monitor.add_alert_callback(on_alert)
    
    print("Iniciando monitoramento por 10 segundos...")
    monitor.start_monitoring()
    
    time.sleep(10)
    
    monitor.stop_monitoring()
    
    # Mostrar resumo
    summary = monitor.get_process_summary()
    print(f"📋 Resumo do Monitoramento:")
    print(f"  - Processos monitorados: {summary['total_processes']}")
    print(f"  - Processos com alta memória: {summary['high_memory_processes']}")
    print(f"  - Processos suspeitos: {summary['suspicious_processes']}")

def demonstrate_notifications():
    """Demonstra sistema de notificações"""
    print(f"\n📢 === SISTEMA DE NOTIFICAÇÕES ===")
    
    notification_manager = NotificationManager()
    notification_manager.start()
    
    # Simular diferentes tipos de notificações
    notification_manager.notify_custom(
        "🚀 RAMRefresher Iniciado",
        "Sistema de monitoramento ativo"
    )
    
    time.sleep(2)
    
    # Simular alerta de memória alta
    from src.core.memory_manager import MemoryStats
    fake_stats = MemoryStats(
        total_mb=16384,
        available_mb=1024,
        used_mb=14336,
        free_mb=1024,
        percent_used=87.5,
        cached_mb=512,
        buffers_mb=256
    )
    
    notification_manager.notify_memory_alert(fake_stats)
    
    time.sleep(2)
    
    # Mostrar estatísticas
    stats = notification_manager.get_stats()
    print(f"📊 Estatísticas de Notificações:")
    print(f"  - Total enviadas: {stats['total_notifications']}")
    print(f"  - Esta hora: {stats['notifications_this_hour']}")
    print(f"  - Sistema ativo: {stats['enabled']}")
    
    notification_manager.stop()

def demonstrate_configuration():
    """Demonstra sistema de configuração"""
    print(f"\n⚙️ === SISTEMA DE CONFIGURAÇÃO ===")
    
    config_manager = ConfigManager()
    
    # Mostrar configurações atuais
    print("📋 Configurações Atuais:")
    summary = config_manager.get_config_summary()
    for key, value in summary.items():
        print(f"  - {key}: {value}")
    
    # Atualizar algumas configurações
    print(f"\n🔧 Atualizando configurações...")
    config_manager.update({
        'memory_warning_threshold': 75.0,
        'auto_refresh_interval': 600,  # 10 minutos
        'notifications_enabled': True
    })
    
    # Validar configurações
    issues = config_manager.validate_config()
    if issues:
        print(f"⚠️ Problemas encontrados: {issues}")
        config_manager.fix_invalid_config()
    else:
        print("✅ Configurações válidas")
    
    print(f"💾 Configurações salvas em: {config_manager.get_config_file_path()}")

def main():
    """Função principal de demonstração"""
    print("🚀 RAMRefresher - Demonstração de Funcionalidades")
    print("=" * 60)
    
    try:
        # Executar demonstrações
        demonstrate_memory_analysis()
        demonstrate_memory_cleanup()
        demonstrate_process_monitoring()
        demonstrate_notifications()
        demonstrate_configuration()
        
        print(f"\n✅ Demonstração concluída!")
        print("Para usar o aplicativo completo, execute: python main.py")
        
    except KeyboardInterrupt:
        print(f"\n👋 Demonstração interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro durante demonstração: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()