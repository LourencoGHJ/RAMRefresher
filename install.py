#!/usr/bin/env python3
"""
Script de instalação automática do RAMRefresher
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 ou superior é necessário!")
        print(f"   Versão atual: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def check_system():
    """Verifica compatibilidade do sistema"""
    system = platform.system()
    if system != "Windows":
        print(f"⚠️ RAMRefresher foi otimizado para Windows")
        print(f"   Sistema atual: {system}")
        print("   Algumas funcionalidades podem não funcionar corretamente")
    else:
        print(f"✅ Windows detectado: {platform.release()}")
    
    return True

def install_dependencies():
    """Instala as dependências necessárias"""
    print("📦 Instalando dependências...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ Arquivo requirements.txt não encontrado!")
        return False
    
    try:
        # Atualizar pip primeiro
        print("🔄 Atualizando pip...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ], check=True, capture_output=True)
        
        # Instalar dependências
        print("📥 Instalando pacotes...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], check=True, capture_output=True, text=True)
        
        print("✅ Dependências instaladas com sucesso!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências:")
        print(f"   {e.stderr}")
        return False

def create_shortcuts():
    """Cria atalhos para facilitar execução"""
    print("🔗 Criando atalhos...")
    
    # Atalho para execução normal
    run_script = Path("run_ramrefresher.bat")
    with open(run_script, 'w', encoding='utf-8') as f:
        f.write(f"""@echo off
cd /d "{Path.cwd()}"
python main.py
pause
""")
    
    # Atalho para execução como administrador
    admin_script = Path("run_as_admin.bat")
    with open(admin_script, 'w', encoding='utf-8') as f:
        f.write(f"""@echo off
cd /d "{Path.cwd()}"
powershell -Command "Start-Process python -ArgumentList 'main.py' -Verb RunAs"
""")
    
    # Atalho para demonstração
    demo_script = Path("run_demo.bat")
    with open(demo_script, 'w', encoding='utf-8') as f:
        f.write(f"""@echo off
cd /d "{Path.cwd()}"
python example_usage.py
pause
""")
    
    print("✅ Atalhos criados:")
    print(f"   - {run_script.name} (execução normal)")
    print(f"   - {admin_script.name} (como administrador)")
    print(f"   - {demo_script.name} (demonstração)")

def check_admin_privileges():
    """Verifica se tem privilégios de administrador"""
    if os.name == 'nt':  # Windows
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if is_admin:
                print("✅ Executando como administrador")
            else:
                print("⚠️ Não está executando como administrador")
                print("   Para funcionalidade completa, execute como admin")
            return is_admin
        except:
            return False
    return True

def create_config_directory():
    """Cria diretório de configuração"""
    if os.name == 'nt':
        config_dir = Path(os.environ.get('APPDATA', '')) / 'RAMRefresher'
    else:
        config_dir = Path.home() / '.ramrefresher'
    
    config_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Diretório de configuração: {config_dir}")
    
    return config_dir

def test_installation():
    """Testa se a instalação foi bem-sucedida"""
    print("🧪 Testando instalação...")
    
    try:
        # Tentar importar módulos principais
        sys.path.append(str(Path("src")))
        
        from src.core.memory_manager import MemoryManager
        from src.core.notifications import NotificationManager
        from src.core.config_manager import ConfigManager
        
        # Teste básico
        memory_manager = MemoryManager()
        stats = memory_manager.get_memory_stats()
        
        print(f"✅ Teste bem-sucedido!")
        print(f"   Memória detectada: {stats.total_mb/1024:.1f} GB")
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def main():
    """Função principal de instalação"""
    print("🚀 RAMRefresher - Instalador Automático")
    print("=" * 50)
    
    # Verificações do sistema
    if not check_python_version():
        input("Pressione Enter para sair...")
        return False
    
    if not check_system():
        response = input("Deseja continuar mesmo assim? (s/N): ")
        if response.lower() not in ['s', 'sim', 'y', 'yes']:
            return False
    
    # Verificar privilégios
    check_admin_privileges()
    
    # Criar diretório de configuração
    config_dir = create_config_directory()
    
    # Instalar dependências
    if not install_dependencies():
        print("❌ Falha na instalação das dependências")
        input("Pressione Enter para sair...")
        return False
    
    # Criar atalhos
    create_shortcuts()
    
    # Testar instalação
    if not test_installation():
        print("❌ Instalação pode estar incompleta")
        input("Pressione Enter para sair...")
        return False
    
    print("\n🎉 Instalação concluída com sucesso!")
    print("\n📋 Próximos passos:")
    print("1. Execute 'run_ramrefresher.bat' para iniciar normalmente")
    print("2. Execute 'run_as_admin.bat' para funcionalidade completa")
    print("3. Execute 'run_demo.bat' para ver demonstração")
    print("4. Leia o README.md para mais informações")
    
    print(f"\n📁 Configurações serão salvas em: {config_dir}")
    
    # Perguntar se quer executar agora
    response = input("\nDeseja executar o RAMRefresher agora? (S/n): ")
    if response.lower() not in ['n', 'no', 'não']:
        try:
            import subprocess
            subprocess.run([sys.executable, "main.py"])
        except Exception as e:
            print(f"❌ Erro ao executar: {e}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Instalação cancelada pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro inesperado durante instalação: {e}")
        import traceback
        traceback.print_exc()
        input("Pressione Enter para sair...")
        sys.exit(1)