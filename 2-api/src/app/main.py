from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()

# Determina o diretório base do arquivo atual (main.py)
# Isso é crucial para localizar templates e arquivos estáticos corretamente,
# especialmente quando o aplicativo é executado de locais diferentes ou dentro do Docker.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Monta os arquivos estáticos (para o CSS)
# O caminho "/static" é o caminho da URL.
# O diretório é onde o StaticFiles procurará os arquivos.
# os.path.join(BASE_DIR, "static") garante que ele procure na pasta 'static'
# relativa a 'main.py'.
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Inicializa o Jinja2Templates
# Da mesma forma, isso diz ao Jinja2 para procurar por templates na pasta 'templates'
# relativa a 'main.py'.
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    # "index.html" é o nome do arquivo de template.
    # {"request": request} é o contexto passado para o template, necessário para o Jinja2.
    return templates.TemplateResponse("index.html", {"request": request})

# Este bloco permite executar o aplicativo diretamente com `python main.py` para testes locais.
# Uvicorn é um servidor ASGI ultrarrápido.
# `host="0.0.0.0"` torna o servidor acessível a partir de outros dispositivos na rede.
# `port=8000` é a porta padrão.
# Para o Docker, o uvicorn é normalmente executado por um script de entrypoint (entrypoint.sh).
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
