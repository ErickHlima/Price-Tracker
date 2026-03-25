📊 Price Tracker

Aplicação desktop em Python para monitoramento automático de preços de produtos em tempo real, com visualização gráfica integrada.

🚀 Funcionalidades

🔗 Inserção de URL de qualquer produto

⏱️ Monitoramento automático em intervalos definidos (em minutos)

📉 Histórico de preços com gráfico dinâmico

💰 Detecção e formatação de preços no padrão brasileiro (R$)

🧠 Sistema inteligente de scraping com fallback (regex + meta tags)

🔄 Atualização contínua sem travamentos (uso de threads)

🌙 Interface moderna com tema dark (CustomTkinter)

🛠️ Tecnologias utilizadas
Python
CustomTkinter
BeautifulSoup
cloudscraper
Matplotlib
Threading (execução em background)

📈 Como funciona

A aplicação acessa a página do produto periodicamente, identifica o preço utilizando padrões visuais ou metadados e armazena os valores ao longo do tempo. Esses dados são exibidos em um gráfico em tempo real, permitindo acompanhar variações de preço facilmente.


⚙️ Instalação
pip install customtkinter cloudscraper beautifulsoup4 matplotlib

▶️ Uso
Execute o script
Cole a URL do produto
Defina o intervalo (em minutos)
Clique em START
Acompanhe o gráfico em tempo real 📊

⚠️ Observações
Funciona melhor com sites que não bloqueiam scraping
Pode exigir ajustes dependendo da estrutura do site
Utiliza técnicas básicas anti-cache para garantir dados atualizados

💡 Possíveis melhorias
Notificações de queda de preço
Suporte a múltiplos produtos simultaneamente
Exportação de histórico (CSV/JSON)
Integração com API de e-commerce
