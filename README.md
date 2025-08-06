# 🚀 RAMRefresher

**Otimizador Inteligente de Memória RAM para Windows**

RAMRefresher é um aplicativo avançado de otimização de memória que vai além dos "limpadores de RAM" tradicionais, oferecendo análise inteligente de processos, detecção de memory leaks e limpeza automatizada.

## ✨ Funcionalidades Principais

### 🧠 Análise Inteligente
- **Monitoramento em tempo real** de uso de memória e processos
- **Detecção automática de memory leaks** com análise de tendências
- **Identificação de processos suspeitos** baseada em comportamento anômalo
- **Whitelist automática** para processos confiáveis e do sistema

### ⚡ Otimização Avançada
- **Limpeza inteligente de RAM** sem reiniciar o PC
- **Modo agressivo** para situações críticas
- **Auto-refresh configurável** baseado em triggers inteligentes
- **Preservação de processos críticos** do sistema

### 📱 Interface Moderna
- **Interface gráfica moderna** com CustomTkinter
- **Tema escuro/claro** personalizável
- **System tray** com ícone dinâmico baseado no uso de RAM
- **Notificações inteligentes** com throttling anti-spam

### 🔍 Monitoramento Avançado
- **Dashboard em tempo real** com métricas detalhadas
- **Lista de processos** com ordenação e filtragem
- **Alertas configuráveis** para uso excessivo de memória
- **Histórico de limpezas** e estatísticas

## 🛠️ Instalação

### Pré-requisitos
- Python 3.8 ou superior
- Windows 10/11 (recomendado executar como administrador)

### Instalação das Dependências
```bash
pip install -r requirements.txt
```

### Execução
```bash
python main.py
```

## 📋 Dependências

- **psutil**: Análise de processos e sistema
- **customtkinter**: Interface gráfica moderna
- **pillow**: Processamento de imagens para ícones
- **plyer**: Notificações do sistema
- **pystray**: Ícone na bandeja do sistema
- **schedule**: Agendamento de tarefas

## ⚙️ Configuração

O RAMRefresher salva suas configurações automaticamente em:
- **Windows**: `%APPDATA%/RAMRefresher/config.json`

### Principais Configurações

#### Monitoramento
- **Intervalo de monitoramento**: Frequência de verificação (padrão: 5s)
- **Thresholds de memória**: Limites para alertas (80% aviso, 90% crítico)
- **Detecção de memory leaks**: Ativar/desativar análise de vazamentos

#### Auto-Refresh
- **Intervalo**: Tempo entre limpezas automáticas (padrão: 5 min)
- **Modo agressivo**: Limpeza mais intensiva
- **Apenas quando idle**: Executar só quando sistema inativo
- **Máximo por hora**: Limite de execuções (padrão: 12)

#### Notificações
- **Alertas de memória**: Notificar uso alto de RAM
- **Alertas de processos**: Notificar processos problemáticos
- **Resultados de limpeza**: Mostrar resultados das otimizações
- **Intervalo mínimo**: Evitar spam de notificações

## 🎯 Diferenciais

### Vs. Limpadores Tradicionais
- **Análise real** de processos ao invés de limpeza cega
- **Detecção de memory leaks** com algoritmos inteligentes
- **Preservação seletiva** de processos importantes
- **Monitoramento contínuo** ao invés de limpeza pontual

### Tecnologia Avançada
- **Análise de tendências** para detectar vazamentos
- **Machine learning básico** para identificar padrões
- **Throttling inteligente** para evitar impacto na performance
- **API do Windows** para limpeza eficiente

## 🔧 Funcionalidades Técnicas

### Detecção de Memory Leaks
```python
# Algoritmo de detecção baseado em:
- Análise de crescimento consistente de memória
- Taxa de crescimento > 5MB/min
- Múltiplas amostras (mínimo 10)
- Exclusão de processos whitelistados
```

### Limpeza Inteligente
```python
# Métodos de otimização:
- Garbage collection do Python
- SetProcessWorkingSetSize (Windows API)
- EmptyWorkingSet para processos selecionados
- Flush de buffers do sistema
```

### System Tray Dinâmico
- **Ícone colorido** baseado no uso de RAM (verde → amarelo → vermelho)
- **Tooltip informativo** com estatísticas em tempo real
- **Menu contextual** com ações rápidas
- **Notificações integradas**

## 📊 Estatísticas e Monitoramento

### Dashboard Principal
- **Uso de memória** em tempo real com gráfico de progresso
- **Top 10 processos** por consumo de memória
- **Estatísticas detalhadas** (total, usado, livre, disponível)
- **Status do sistema** e alertas ativos

### Histórico
- **Log de limpezas** com timestamps e resultados
- **Estatísticas de eficiência** (memória liberada, taxa de sucesso)
- **Histórico de alertas** e ações tomadas

## 🛡️ Segurança

### Proteções Implementadas
- **Whitelist automática** para processos críticos do sistema
- **Validação de processos** antes de qualquer ação
- **Modo seguro** que evita interferir em processos essenciais
- **Logs detalhados** para auditoria

### Processos Protegidos
```
Sistema: svchost.exe, dwm.exe, explorer.exe, csrss.exe
Confiáveis: chrome.exe, firefox.exe, code.exe, steam.exe
```

## 🎨 Interface

### Tema Escuro Moderno
- **Design clean** com CustomTkinter
- **Cores adaptativas** baseadas no estado do sistema
- **Animações suaves** e feedback visual
- **Responsivo** e redimensionável

### Acessibilidade
- **Tooltips informativos** em todos os controles
- **Atalhos de teclado** para ações principais
- **Notificações visuais** e sonoras (opcional)
- **Modo de alto contraste** disponível

## 🔄 Roadmap

### Próximas Funcionalidades
- [ ] **Perfis de configuração** para diferentes cenários
- [ ] **Gráficos históricos** de uso de memória
- [ ] **Integração com Task Manager** do Windows
- [ ] **API REST** para controle remoto
- [ ] **Plugins** para funcionalidades customizadas

### Melhorias Planejadas
- [ ] **Machine learning** para otimização preditiva
- [ ] **Integração com antivírus** para detecção de malware
- [ ] **Modo gaming** com otimizações específicas
- [ ] **Suporte multi-idioma**

## 📝 Licença

Este projeto é de código aberto. Desenvolvido para fins educacionais e de otimização de sistema.

## 🤝 Contribuição

Contribuições são bem-vindas! Por favor:
1. Faça fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Abra um Pull Request

## 📞 Suporte

Para problemas ou sugestões:
- Abra uma **Issue** no GitHub
- Verifique os **logs** em `%APPDATA%/RAMRefresher/logs/`
- Execute com **privilégios de administrador** para funcionalidade completa

---

**⚡ RAMRefresher - Otimização inteligente de memória RAM para Windows**