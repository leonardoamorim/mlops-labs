import os
import io
import base64
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from typing import List

from langchain_core.pydantic_v1 import BaseModel, Field

# LangChain e Pydantic para estrutura e parsing
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

# Carregar variáveis de ambiente do arquivo .env na raiz de 'src'
# Ideal para desenvolvimento local sem Docker via `python src/app/main.py`
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# Verificação explícita da chave de API para depuração.
# Em um ambiente de produção, um erro seria levantado se a chave estivesse ausente.
if not os.getenv("GOOGLE_API_KEY"):
    print("AVISO: A variável de ambiente GOOGLE_API_KEY não está definida.")

# --- Definição da Estrutura de Saída ---
class RecipeAnalysis(BaseModel):
    """Estrutura para análise de uma receita a partir de uma imagem."""
    dish_name: str = Field(description="O nome do prato na imagem.")
    ingredients: List[str] = Field(description="Uma lista dos ingredientes prováveis.")
    calories: int = Field(description="A estimativa de calorias totais.")
    is_healthy: bool = Field(description="Um booleano indicando se a refeição é saudável.")
    reason: str = Field(description="Uma breve justificativa sobre por que é ou não saudável.")

# --- Configuração da Aplicação FastAPI ---
app = FastAPI(title="Analisador de Receitas com IA")

# Diretório base para encontrar templates e arquivos estáticos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# --- Lógica do Agente com LangChain ---
# 1. Parser: Define como a saída do LLM deve ser estruturada
parser = PydanticOutputParser(pydantic_object=RecipeAnalysis)

# 2. Modelo: Inicializa o modelo multimodal do Gemini
# A chave de API é lida das variáveis de ambiente.
# Passá-la explicitamente para o construtor garante que ela seja usada.
model = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0,
)

# 3. Prompt Template: Combina as instruções, o formato desejado e a entrada do usuário
prompt_template = """
Você é um nutricionista especialista. Analise a imagem de comida fornecida.
{format_instructions}
Com base na imagem, forneça a análise nutricional no formato JSON solicitado.
A imagem do prato é a seguinte:
"""

prompt = ChatPromptTemplate.from_messages([
    ("human", [
        {"type": "text", "text": prompt_template},
        {"type": "image_url", "image_url": "data:image/jpeg;base64,{image_data}"}
    ])
]).partial(format_instructions=parser.get_format_instructions())

# 4. Chain: Encadeia o prompt, o modelo e o parser
chain = prompt | model | parser

# --- Endpoints da API ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Renderiza a página inicial com o formulário de upload."""
    return templates.TemplateResponse("index.html", {"request": request, "analysis": None})

@app.post("/", response_class=HTMLResponse)
async def analyze_image(request: Request, image_file: UploadFile = File(None)):
    """Recebe uma imagem, a analisa com o LLM e retorna os resultados."""
    if not image_file or not image_file.content_type.startswith("image/"):
        error_msg = "Por favor, envie um arquivo de imagem válido."
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": error_msg, "analysis": None}
        )

    # Lê o conteúdo da imagem e converte para base64
    contents = await image_file.read()
    image_base64 = base64.b64encode(contents).decode("utf-8")

    # Invoca a cadeia LangChain com a imagem
    try:
        analysis_result = chain.invoke({"image_data": image_base64})
    except Exception as e:
        print(f"Erro ao invocar a cadeia LangChain: {e}")
        error_msg = "Não foi possível analisar a imagem. Verifique se sua chave de API do Google está configurada corretamente e tente novamente."
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": error_msg, "analysis": None}
        )

    # Renderiza o template com os resultados da análise
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "analysis": analysis_result, "error": None}
    )
