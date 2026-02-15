"""
Nome do Projeto: WhatsAuto Bot - Assistente de Automação
Autor: Diego (21Programe)
Descrição: Bot de atendimento automático utilizando Selenium e Python.
           Implementa padrão Singleton para evitar respostas duplicadas (Anti-Spam).
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import NoSuchElementException
import time
import os
import config

# --- LISTA DE MEMÓRIA (ANTI-SPAM) ---
# Aqui guardamos os nomes de quem já recebeu a mensagem automática hoje.
usuarios_respondidos = set()

def obter_nome_contato(driver) -> str:
    """Busca o nome do contato ou grupo aberto no cabeçalho do chat."""
    try:
        # Busca o nome no topo da conversa (Header)
        nome_elemento = driver.find_element(By.XPATH, '//*[@id="main"]//header//span[@dir="auto"]')
        return nome_elemento.text
    except:
        return "Desconhecido"

def iniciar_bot() -> None:
    print("--- 🚀 Iniciando Bot Profissional (Modo Anti-Spam) ---")
    
    # 1. Configuração de Diretórios
    dir_path = os.getcwd()
    profile_dir = os.path.join(dir_path, config.NOME_PASTA_SESSAO)
    
    # 2. Configuração do Driver (Chrome)
    chrome_options = Options()
    chrome_options.add_argument(f"user-data-dir={profile_dir}")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # chrome_options.add_argument("--headless") # Descomente para rodar em 2o plano
    
    try:
        servico = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=servico, options=chrome_options)
        driver.get("https://web.whatsapp.com")
        
        print("\n⏳ Aguardando sincronização com WhatsApp Web...")
        time.sleep(15)
        print("\n>> 🟢 Sistema Online! Monitorando mensagens...")

        # 3. Loop Principal
        while True:
            try:
                # Busca notificações (bolinhas verdes)
                notificacoes = driver.find_elements(By.XPATH, '//span[@aria-label and contains(@aria-label, "não lida")]')
                
                if notificacoes:
                    # Clica na primeira conversa com notificação
                    notificacoes[0].click()
                    time.sleep(2) # Tempo de carregamento do chat (Essencial)
                    
                    # --- LÓGICA ANTI-SPAM ---
                    nome_contato = obter_nome_contato(driver)
                    
                    if nome_contato in usuarios_respondidos:
                        print(f"   [INFO] Mensagem de '{nome_contato}' ignorada (Já respondido nesta sessão).")
                        # Marca como lida saindo da conversa (ESC)
                        webdriver.ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                        time.sleep(1)
                        continue # Pula para a próxima iteração do loop
                    
                    # Se não foi respondido, prossegue:
                    print(f"\n📩 Nova interação de: {nome_contato}")
                    
                    # Busca Caixa de Texto (Estratégia Múltipla)
                    caixa_texto = None
                    seletores = [
                        '//*[@id="main"]//footer//*[@contenteditable="true"]',
                        '//div[@contenteditable="true"][@data-tab="10"]',
                        '//footer//div[@contenteditable="true"]',
                        '//div[@contenteditable="true"]'
                    ]
                    
                    for xpath in seletores:
                        try:
                            elemento = driver.find_element(By.XPATH, xpath)
                            if elemento:
                                caixa_texto = elemento
                                break
                        except:
                            continue

                    if caixa_texto:
                        print("   [ACTION] Enviando resposta automática...")
                        caixa_texto.click()
                        time.sleep(0.5)
                        
                        # Digita e Envia
                        caixa_texto.send_keys(config.MENSAGEM_RESPOSTA)
                        time.sleep(1)
                        caixa_texto.send_keys(Keys.ENTER)
                        
                        # Adiciona à lista de memória
                        usuarios_respondidos.add(nome_contato)
                        print(f"   ✅ Sucesso! '{nome_contato}' adicionado à lista de respondidos.")
                        
                        webdriver.ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                    else:
                        print("   ❌ Erro: Caixa de texto não encontrada.")
                        webdriver.ActionChains(driver).send_keys(Keys.ESCAPE).perform()

            except Exception as e:
                # Log de erro silencioso para não sujar o terminal
                pass
            
            time.sleep(2) # Intervalo entre verificações

    except Exception as erro_fatal:
        print(f"❌ Erro Crítico: {erro_fatal}")

if __name__ == "__main__":
    iniciar_bot()