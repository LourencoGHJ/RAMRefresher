# 🚀 Guia de Início Rápido - RAMRefresher

## 📥 Instalação Rápida

### Opção 1: Instalação Automática (Recomendada)
```bash
python install.py
```

### Opção 2: Instalação Manual
```bash
pip install -r requirements.txt
python main.py
```

### Opção 3: Usar Script Batch (Windows)
```bash
run.bat
```

## 🎯 Primeiro Uso

1. **Execute como Administrador** para funcionalidade completa
2. O aplicativo iniciará com **monitoramento ativo**
3. **Ícone aparecerá na bandeja** do sistema
4. **Interface principal** mostrará estatísticas em tempo real

## ⚡ Funcionalidades Principais

### 🔄 Limpeza Manual
- **Botão "Refresh RAM"**: Limpeza normal
- **Botão "Refresh Agressivo"**: Limpeza intensiva
- **Resultados em tempo real**: Mostra memória liberada

### 👁️ Monitoramento
- **Dashboard em tempo real**: Uso de memória e processos
- **Detecção automática**: Memory leaks e processos suspeitos
- **Alertas inteligentes**: Notificações quando necessário

### 🔧 Auto-Refresh
- **Ativar/desativar**: Switch na interface principal
- **Configurável**: Intervalo, modo agressivo, triggers
- **Inteligente**: Só executa quando necessário

### 📊 System Tray
- **Ícone dinâmico**: Cor muda conforme uso de RAM
- **Menu completo**: Todas as funções acessíveis
- **Notificações**: Resultados e alertas

## ⚙️ Configurações Importantes

### Primeira Configuração
1. Abrir **"Configurações"** na interface
2. Ajustar **thresholds de memória** (padrão: 80% aviso, 90% crítico)
3. Configurar **auto-refresh** se desejado
4. Ativar/desativar **notificações**

### Configurações Recomendadas

#### Para Uso Geral
```
- Monitoramento: Ativado
- Auto-refresh: Desativado (manual)
- Notificações: Ativadas
- Threshold de aviso: 80%
```

#### Para Gaming
```
- Auto-refresh: Ativado (apenas quando idle)
- Intervalo: 10 minutos
- Modo agressivo: Ativado
- Notificações: Reduzidas
```

#### Para Servidores
```
- Auto-refresh: Ativado
- Intervalo: 5 minutos
- Monitoramento intensivo: Ativado
- Logs detalhados: Ativados
```

## 🛠️ Solução de Problemas

### Problema: "Acesso Negado"
**Solução**: Execute como administrador
```bash
# Windows
run_as_admin.bat
```

### Problema: Notificações não aparecem
**Solução**: Verificar configurações do Windows
1. Configurações → Sistema → Notificações
2. Permitir notificações para Python/RAMRefresher

### Problema: Pouca memória liberada
**Causa**: Sistema já otimizado ou processos protegidos
**Normal**: Sistemas bem mantidos liberam pouca memória

### Problema: Interface não abre
**Solução**: Verificar dependências
```bash
pip install -r requirements.txt
python -c "import customtkinter; print('OK')"
```

## 📋 Comandos Úteis

### Executar Demonstração
```bash
python example_usage.py
```

### Verificar Status
```bash
python -c "from src.core.memory_manager import MemoryManager; m=MemoryManager(); print(f'RAM: {m.get_memory_stats().percent_used:.1f}%')"
```

### Limpeza Manual via Script
```python
from src.core.memory_manager import MemoryManager
manager = MemoryManager()
result = manager.refresh_ram()
print(f"Liberados: {result['memory_freed_mb']:.1f}MB")
```

## 🔍 Monitoramento Avançado

### Detectar Memory Leaks
```python
from src.core.memory_manager import MemoryManager
manager = MemoryManager()
leaks = manager.detect_memory_leaks()
for leak in leaks:
    print(f"{leak.name}: {leak.memory_mb:.1f}MB")
```

### Top Processos por Memória
```python
processes = manager.get_process_list()[:10]
for i, proc in enumerate(processes, 1):
    print(f"{i}. {proc.name}: {proc.memory_mb:.1f}MB")
```

## 📊 Interpretando Resultados

### Uso de Memória
- **< 70%**: Normal ✅
- **70-85%**: Atenção ⚠️
- **85-95%**: Alto 🟠
- **> 95%**: Crítico 🔴

### Limpeza de RAM
- **> 100MB liberados**: Excelente resultado 🎉
- **50-100MB**: Bom resultado ✅
- **10-50MB**: Resultado normal ℹ️
- **< 10MB**: Sistema já otimizado 💚

### Memory Leaks
- **Crescimento > 5MB/min**: Suspeito 🔍
- **Crescimento > 20MB/min**: Provável leak ⚠️
- **Crescimento > 50MB/min**: Leak confirmado 🚨

## 🎯 Dicas de Uso

### Para Máxima Eficiência
1. **Execute como admin** sempre
2. **Configure auto-refresh** para horários de baixo uso
3. **Monitore processos** regularmente
4. **Use modo agressivo** apenas quando necessário

### Para Mínimo Impacto
1. **Desative auto-refresh**
2. **Use apenas limpeza manual**
3. **Configure thresholds altos** (90%+)
4. **Minimize notificações**

### Para Debugging
1. **Ative modo debug** nas configurações
2. **Monitore logs** em `%APPDATA%/RAMRefresher/`
3. **Use demonstração** para testar funcionalidades

## 📞 Suporte

### Logs do Sistema
```
Windows: %APPDATA%/RAMRefresher/logs/
Linux/Mac: ~/.ramrefresher/logs/
```

### Configurações
```
Windows: %APPDATA%/RAMRefresher/config.json
Linux/Mac: ~/.ramrefresher/config.json
```

### Comandos de Diagnóstico
```bash
# Verificar instalação
python install.py

# Testar funcionalidades
python example_usage.py

# Verificar dependências
pip list | findstr -i "psutil customtkinter pillow"
```

---

**🎉 Aproveite o RAMRefresher! Seu sistema agradece! 🚀**