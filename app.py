import streamlit as st
import requests
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, date
import base64
import os
import random
import re

# --- Configuração da Página ---
st.set_page_config(page_title="Lotofácil 2026", layout="centered")

st.write("Desenvolvido por Lucas Nascentes")

PRIMEIRO_DIA_MES = date.today().replace(day=1)

# --- Jogos ---
GAMES: List[List[int]] = [
    [2, 3, 4, 6, 7, 8, 11, 12, 14, 16, 17, 18, 21, 22, 23],
    [1, 4, 5, 8, 9, 10, 12, 13, 15, 19, 20, 22, 23, 24, 25],
    [1, 2, 4, 6, 7, 8, 9, 12, 13, 17, 18, 21, 22, 23, 24],
    [2, 4, 5, 6, 7, 8, 10, 14, 16, 18, 19, 20, 21, 24, 25],
]

EXTRA_GAMES: List[List[int]] = [
    [3, 4, 5, 8, 9, 10, 13, 14, 15, 18, 19, 20, 23, 24, 25],
    [3, 5, 6, 7, 10, 11, 12, 13, 16, 17, 18, 20, 21, 22, 23],
    [3, 4, 7, 8, 9, 11, 12, 13, 14, 17, 18, 19, 22, 23, 24],
]

# --- Endereços das fontes ---
CAIXA_URL = "https://servicebus2.caixa.gov.br/portaldeloterias/api/lotofacil"
GUIDI_URL = "https://api.guidi.dev.br/loteria/lotofacil"
DEUNOBICHO_URL = "https://deunobicho.online/api/loterias/lotofacil"
PORTAL_HOLANDA = "https://www.portaldoholanda.com.br/loterias/lotofacil"
ESPELHO_BASE = (
    "https://raw.githubusercontent.com/maickon/free-apiloterias/"
    "refs/heads/master/database/lotofacil"
)

VALOR_JOGO_EXTRA = 3.50
QTD_JOGOS_EXTRAS_DIA = 3

LIMITE_CONCURSOS_BUSCA = 200
MAX_FALHAS_SEGUIDAS = 5
TIMEOUT_SEGUNDOS = 15


# --- Visual (CSS) ---
def aplicar_tema_visual(modo: str):
    """
    modo: "Claro" ou "Escuro"
    """
    light_vars = """
      :root{
        --max: 980px;
        --space-1: 8px;
        --space-2: 12px;
        --space-3: 16px;
        --space-4: 20px;
        --space-5: 24px;
        --radius-1: 12px;
        --radius-2: 16px;
        --blue: #1F5AFF;
        --blue-border: rgba(31,90,255,0.16);
        --text: rgba(15,23,42,0.92);
        --muted: rgba(15,23,42,0.70);
        --card-bg: rgba(2, 6, 23, 0.02);
        --chip-bg: rgba(31,90,255,0.07);
        --chip-border: rgba(31,90,255,0.20);
        --chip-muted-bg: rgba(148,163,184,0.12);
        --chip-muted-border: rgba(148,163,184,0.35);
        --chip-muted-text: #334155;
        --chip-ok-bg: rgba(16,185,129,0.10);
        --chip-ok-border: rgba(16,185,129,0.25);
        --chip-ok-text: #059669;
        --header-grad-a: rgba(31,90,255,0.14);
        --header-grad-b: rgba(31,90,255,0.03);
        --header-splash: rgba(31,90,255,0.34);
        --header-caption: rgba(15, 23, 42, 0.62);
      }
    """
    dark_vars = """
      :root{
        --max: 980px;
        --space-1: 8px;
        --space-2: 12px;
        --space-3: 16px;
        --space-4: 20px;
        --space-5: 24px;
        --radius-1: 12px;
        --radius-2: 16px;
        --blue: #7AA2FF;
        --blue-border: rgba(122,162,255,0.22);
        --text: rgba(241,245,249,0.94);
        --muted: rgba(226,232,240,0.72);
        --card-bg: rgba(255,255,255,0.05);
        --chip-bg: rgba(122,162,255,0.12);
        --chip-border: rgba(122,162,255,0.30);
        --chip-muted-bg: rgba(148,163,184,0.10);
        --chip-muted-border: rgba(148,163,184,0.26);
        --chip-muted-text: rgba(241,245,249,0.86);
        --chip-ok-bg: rgba(16,185,129,0.18);
        --chip-ok-border: rgba(16,185,129,0.36);
        --chip-ok-text: rgba(167,243,208,0.96);
        --header-grad-a: rgba(122,162,255,0.18);
        --header-grad-b: rgba(122,162,255,0.04);
        --header-splash: rgba(122,162,255,0.40);
        --header-caption: rgba(226,232,240,0.76);
      }
    """

    if modo == "Escuro":
        vars_css = dark_vars
        force_page = """
          body, .stApp{
            background: #0b1220 !important;
            color: var(--text) !important;
          }
        """
    else:
        vars_css = light_vars
        force_page = """
          body, .stApp{
            background: #ffffff !important;
            color: var(--text) !important;
          }
        """

    st.markdown(
        f"""
        <style>
          {vars_css}
          .block-container{{
            padding-top: 1.1rem;
            padding-bottom: 2rem;
            max-width: var(--max);
            display: flex;
            flex-direction: column;
            align-items: center;
          }}
          {force_page}
          .stMarkdown, .stMarkdown p, .stMarkdown span, .stText, label, div, p, h1, h2, h3, h4, h5, h6 {{
            color: var(--text);
            text-align: center !important;
          }}
          .stCaption, .stCaption p {{
            color: var(--muted) !important;
            text-align: center !important;
          }}
          .stNumberInput label, .stDateInput label {{
             width: 100%;
          }}
          div[data-testid="stNumberInput"], div[data-testid="stDateInput"] {{
              width: 100%;
              display: flex;
              flex-direction: column;
              align-items: center;
          }}
          #lf-header{{
            position: relative;
            overflow: hidden;
            padding: var(--space-4) var(--space-4);
            border-radius: var(--radius-2);
            background: linear-gradient(135deg, var(--header-grad-a), var(--header-grad-b));
            border: 1px solid var(--blue-border);
            margin-bottom: var(--space-3);
            text-align: center;
            width: 100%;
          }}
          #lf-header::before{{
            content:"";
            position:absolute;
            top:-85px;
            right:-85px;
            width: 260px;
            height: 260px;
            background: radial-gradient(circle at 35% 35%, var(--header-splash), rgba(0,0,0,0) 70%);
            transform: rotate(12deg);
          }}
          #lf-header .title{{
            font-size: 1.75rem;
            font-weight: 850;
            margin: 0;
            letter-spacing: -0.6px;
            color: var(--text);
          }}
          #lf-header .subtitle{{
            margin: 6px 0 0 0;
            font-size: 0.98rem;
            color: var(--blue);
            font-weight: 650;
          }}
          #lf-header .caption{{
            margin-top: 6px;
            color: var(--header-caption);
            font-size: 0.92rem;
          }}
          div.stButton > button{{
            border-radius: var(--radius-1);
            padding: 0.55rem 1rem;
            font-weight: 650;
          }}
          div.stButton {{
            display: flex;
            justify-content: center;
          }}
          .chip-wrap{{
              display:flex;
              flex-wrap:wrap;
              gap: 12px;
              margin: 20px 0;
              justify-content: center;
          }}
          .chip{{
            width:50px; height:50px;
            border-radius:999px;
            display:inline-flex;
            align-items:center;
            justify-content:center;
            font-weight:750;
            font-size:16px;
            user-select:none;
            border:1px solid var(--chip-border);
            background: var(--chip-bg);
            color: var(--blue);
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
          }}
          .chip--ok{{
            border:1px solid rgba(16,185,129,0.4);
            background: rgba(16,185,129,0.15);
            color: #059669;
          }}
          .stApp[data-theme="dark"] .chip--ok {{
             color: #6ee7b7;
          }}
          .chip--bad{{
            border:1px solid rgba(239, 68, 68, 0.4);
            background: rgba(239, 68, 68,0.15);
            color: #b91c1c;
          }}
          .stApp[data-theme="dark"] .chip--bad {{
             color: #fca5a5;
          }}
          .chip--muted{{
            border:1px solid var(--chip-muted-border);
            background: var(--chip-muted-bg);
            color: var(--chip-muted-text);
          }}
          .chip--combinado{{
            border:1px solid rgba(234, 179, 8, 0.4);
            background: rgba(234, 179, 8, 0.15);
            color: #ca8a04;
          }}
          .stApp[data-theme="dark"] .chip--combinado {{
             color: #fde047;
          }}
          .chip--metodo-mais{{
            border:1px solid rgba(59, 130, 246, 0.4);
            background: rgba(59, 130, 246, 0.15);
            color: #1d4ed8;
          }}
          .stApp[data-theme="dark"] .chip--metodo-mais {{
             color: #93c5fd;
          }}
          .chip--metodo-menos{{
            border:1px solid rgba(249, 115, 22, 0.4);
            background: rgba(249, 115, 22, 0.15);
            color: #ea580c;
          }}
          .stApp[data-theme="dark"] .chip--metodo-menos {{
             color: #fdba74;
          }}
          [data-testid="stMetric"]{{
            background: var(--card-bg);
            padding: var(--space-3);
            border-radius: var(--radius-1);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
          }}
          [data-testid="stMetricLabel"] {{
             width: 100%;
             justify-content: center;
          }}
          [data-testid="stMetricValue"] {{
             width: 100%;
             text-align: center;
          }}
          hr{{ margin: 1.5rem 0; opacity: 0.55; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <style>
          .status-wrap{
            width: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
          }
          .status-img{
            width: 60px;
            height: auto;
            display: block;
          }
          .status-emoji{
            font-size: 34px;
            line-height: 1;
            display: block;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def img_to_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    ext = path.split(".")[-1].lower()
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def render_status(ok: bool) -> str:
    arquivo = "certo.png" if ok else "errado.png"
    if os.path.exists(arquivo):
        try:
            uri = img_to_data_uri(arquivo)
            return (
                f'<div class="status-wrap">'
                f'<img class="status-img" src="{uri}" alt="status">'
                f'</div>'
            )
        except Exception:
            pass
    emoji = "✅" if ok else "❌"
    return f'<div class="status-wrap"><span class="status-emoji">{emoji}</span></div>'


def render_chips(nums: List[int], variant: str = "default"):
    cls = "chip"
    if variant == "ok":
        cls += " chip--ok"
    elif variant == "bad":
        cls += " chip--bad"
    elif variant == "muted":
        cls += " chip--muted"
    elif variant == "combinado":
        cls += " chip--combinado"
    elif variant == "metodo-mais":
        cls += " chip--metodo-mais"
    elif variant == "metodo-menos":
        cls += " chip--metodo-menos"

    html = '<div class="chip-wrap">' + "".join(
        f'<span class="{cls}">{n:02d}</span>' for n in nums
    ) + "</div>"
    st.markdown(html, unsafe_allow_html=True)


def render_chips_com_acertos(nums: List[int], acertos_set: set):
    html_parts = ['<div class="chip-wrap">']
    for n in nums:
        cls = "chip chip--ok" if n in acertos_set else "chip chip--muted"
        html_parts.append(f'<span class="{cls}">{n:02d}</span>')
    html_parts.append("</div>")
    st.markdown("".join(html_parts), unsafe_allow_html=True)


# --- Utilitários ---
def formatar_moeda_br(valor: float) -> str:
    cent = int(round(float(valor) * 100))
    sinal = "-" if cent < 0 else ""
    cent_abs = abs(cent)
    reais = cent_abs // 100
    centavos = cent_abs % 100
    reais_str = f"{reais:,}".replace(",", ".")
    return f"{sinal}R$ {reais_str},{centavos:02d}"


def _to_float_brasil(valor: Any) -> float:
    try:
        if isinstance(valor, bool):
            return 0.0
        if isinstance(valor, (int, float)):
            return float(valor)
        s = str(valor).strip().replace("R$", "").replace(" ", "")
        if not s:
            return 0.0
        if "," in s:
            s = s.replace(".", "").replace(",", ".")
        return float(s)
    except Exception:
        return 0.0


def _headers() -> Dict[str, str]:
    return {
        "Accept": "application/json, text/html, */*",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
        "Referer": "https://loterias.caixa.gov.br/",
    }


def _to_int_list(val: Any) -> List[int]:
    if not isinstance(val, list):
        return []
    out: List[int] = []
    for x in val:
        try:
            out.append(int(str(x).strip()))
        except Exception:
            return []
    return out


def _extrair_premios(data: Dict[str, Any]) -> Dict[int, float]:
    """
    Converte as estruturas de premiação conhecidas para {acertos: valor}.
    """
    premios: Dict[int, float] = {}
    rateios = (
        data.get("listaRateioPremio")
        or data.get("premios")
        or data.get("premiacoes")
        or []
    )
    if isinstance(rateios, dict):
        rateios = [rateios]
    if not isinstance(rateios, list):
        return premios

    for item in rateios:
        if not isinstance(item, dict):
            continue

        acertos = item.get("acertos")
        faixa = item.get("faixa")

        if acertos is None and faixa is not None:
            try:
                acertos = 16 - int(faixa)
            except Exception:
                acertos = None
        if acertos is None:
            continue
        try:
            acertos = int(acertos)
        except Exception:
            continue

        valor = item.get("valorPremio")
        if valor is None:
            valor = item.get("valor")
        if valor is None:
            valor = item.get("premio")
        if valor is None:
            valor = item.get("valor_premio", 0)

        premios[acertos] = _to_float_brasil(valor)

    return premios


def _normalizar_registro(data: Any) -> Dict[str, Any]:
    """
    Formato único usado pelo app:
      {"numero", "data", "dezenas", "premios", "fonte"}
    """
    if isinstance(data, list):
        if not data:
            raise RuntimeError("Resposta da API veio vazia.")
        data = data[0]

    if not isinstance(data, dict):
        raise RuntimeError("Resposta da API não é um objeto JSON válido.")

    if data.get("error"):
        raise RuntimeError(str(data.get("message") or data.get("error")))

    dezenas = (
        _to_int_list(data.get("dezenasSorteadasOrdemSorteio"))
        or _to_int_list(data.get("listaDezenas"))
        or _to_int_list(data.get("numeros"))
        or _to_int_list(data.get("dezenas"))
        or _to_int_list(data.get("dezenasSorteadas"))
    )

    numero_bruto = (
        data.get("numero")
        or data.get("concurso")
        or data.get("numeroConcurso")
    )
    try:
        numero = int(numero_bruto) if numero_bruto is not None else None
    except Exception:
        numero = None

    data_txt = (
        data.get("dataApuracao")
        or data.get("data")
        or data.get("dataSorteio")
        or ""
    )

    return {
        "numero": numero,
        "data": str(data_txt).strip(),
        "dezenas": sorted(dezenas),
        "premios": _extrair_premios(data),
        "fonte": "",
    }


def _validar_registro(registro: Dict[str, Any], concurso_pedido: Optional[int]) -> None:
    dezenas = registro.get("dezenas") or []

    if len(dezenas) != 15:
        raise RuntimeError(f"Esperava 15 dezenas sorteadas, vieram {len(dezenas)}.")
    if len(set(dezenas)) != 15:
        raise RuntimeError("As dezenas sorteadas vêm duplicadas.")
    if any(d < 1 or d > 25 for d in dezenas):
        raise RuntimeError("Há dezenas fora do intervalo 1..25.")

    if concurso_pedido is not None:
        numero = registro.get("numero")
        if numero is not None and int(numero) != int(concurso_pedido):
            raise RuntimeError(
                f"a fonte retornou o concurso {numero} em vez de {concurso_pedido}"
            )


def parse_data_concurso(registro: Dict[str, Any]) -> date:
    s = (registro.get("data") or "").strip()
    if not s:
        raise RuntimeError("Não encontrei a data do concurso no retorno da API.")
    try:
        return datetime.strptime(s, "%d/%m/%Y").date()
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).date()
    except ValueError:
        raise RuntimeError(f"Formato de data inesperado: {s}")


# --- Leitura do Portal do Holanda (funciona fora do Brasil) ---
def _limpar_html(html: str) -> str:
    txt = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    txt = re.sub(r"(?s)<[^>]+>", " ", txt)
    txt = txt.replace("&nbsp;", " ").replace("&amp;", "&")
    txt = re.sub(r"\s+", " ", txt)
    return txt.strip()


def _parse_portal_holanda(html: str, esperado: int) -> Dict[str, Any]:
    txt = _limpar_html(html)

    m_num = re.search(r"Concurso\s+(\d{1,5})", txt)
    if not m_num:
        raise RuntimeError("página sem número de concurso")
    if int(m_num.group(1)) != int(esperado):
        raise RuntimeError(
            f"página é do concurso {m_num.group(1)}, não do {esperado}"
        )

    dezenas: List[int] = []

    m_ord = re.search(
        r"Na ordem do sorteio[^0-9]{0,20}((?:\d{1,2}\s*(?:[-–—,/]\s*)?){15})",
        txt,
    )
    if m_ord:
        brutos = [int(x) for x in re.findall(r"\d{1,2}", m_ord.group(1))]
        if len(brutos) == 15:
            dezenas = brutos

    if len(dezenas) != 15:
        itens = re.findall(r"<li[^>]*>\s*(\d{1,2})\s*</li>", html)
        vistos: List[int] = []
        for it in itens:
            v = int(it)
            if 1 <= v <= 25 and v not in vistos:
                vistos.append(v)
        if len(vistos) >= 15:
            dezenas = vistos[:15]

    if len(dezenas) != 15:
        raise RuntimeError("não consegui ler as 15 dezenas na página")

    m_data = re.search(r"Sorteado[^0-9]{0,40}(\d{2}/\d{2}/\d{4})", txt)
    data_txt = m_data.group(1) if m_data else ""

    premios: Dict[int, float] = {}
    for m in re.finditer(
        r"(\d{1,2})\s*acertos\s+([\d.]+)\s+R\$\s*([\d.]+,\d{2})", txt
    ):
        ac = int(m.group(1))
        if 11 <= ac <= 15:
            premios[ac] = _to_float_brasil(m.group(3))

    registro = {
        "numero": int(esperado),
        "data": data_txt,
        "dezenas": sorted(dezenas),
        "premios": premios,
        "fonte": "",
    }
    _validar_registro(registro, esperado)
    return registro


def _buscar_portal_holanda(concurso: int) -> Dict[str, Any]:
    url = f"{PORTAL_HOLANDA}/{int(concurso)}"
    r = requests.get(url, headers=_headers(), timeout=TIMEOUT_SEGUNDOS)
    if r.status_code == 404:
        raise RuntimeError("404 (concurso ainda não publicado)")
    r.raise_for_status()
    return _parse_portal_holanda(r.text, int(concurso))


def _sondar_portal(base: int, tentativas: int = 8) -> Optional[Dict[str, Any]]:
    """
    A partir de um número conhecido, avança enquanto as páginas existirem.
    Devolve o concurso mais recente encontrado.
    """
    melhor: Optional[Dict[str, Any]] = None
    falhas = 0

    for i in range(tentativas):
        n = base + i
        try:
            registro = _buscar_portal_holanda(n)
            melhor = registro
            falhas = 0
        except Exception:
            falhas += 1
            if melhor is not None:
                break
            if falhas >= 3:
                break

    return melhor


# --- Fontes em JSON ---
def _get_json(url: str) -> Any:
    r = requests.get(url, headers=_headers(), timeout=TIMEOUT_SEGUNDOS)
    if r.status_code == 403:
        raise RuntimeError("403 Forbidden (bloqueio de acesso automatizado)")
    if r.status_code == 404:
        raise RuntimeError("404 (não encontrado nesta fonte)")
    r.raise_for_status()
    return r.json()


def _buscar_caixa(concurso: Optional[int]) -> Dict[str, Any]:
    url = CAIXA_URL if concurso is None else f"{CAIXA_URL}/{concurso}"
    registro = _normalizar_registro(_get_json(url))
    _validar_registro(registro, concurso)
    return registro


def _buscar_guidi(concurso: Optional[int]) -> Dict[str, Any]:
    alvo = concurso if concurso is not None else "ultimo"
    registro = _normalizar_registro(_get_json(f"{GUIDI_URL}/{alvo}"))
    _validar_registro(registro, concurso)
    return registro


def _buscar_deunobicho() -> Dict[str, Any]:
    registro = _normalizar_registro(_get_json(DEUNOBICHO_URL))
    _validar_registro(registro, None)
    return registro


def _buscar_espelho(concurso: Optional[int]) -> Dict[str, Any]:
    alvo = concurso if concurso is not None else "_ultimo"
    registro = _normalizar_registro(_get_json(f"{ESPELHO_BASE}/{alvo}.json"))
    _validar_registro(registro, concurso)
    return registro


def _marca(registro: Dict[str, Any], rotulo: str) -> Dict[str, Any]:
    registro["fonte"] = rotulo
    return registro


# --- Busca principal ---
@st.cache_data(ttl=300)
def _buscar_remoto(concurso: Optional[int]) -> Dict[str, Any]:
    erros: List[str] = []

    # 1) Caixa oficial (funciona bem com IP no Brasil)
    try:
        return _marca(_buscar_caixa(concurso), "Caixa oficial")
    except Exception as e:
        erros.append(f"Caixa oficial: {e}")

    # 2) API guidi (também só IP Brasil)
    try:
        return _marca(_buscar_guidi(concurso), "API guidi")
    except Exception as e:
        erros.append(f"API guidi: {e}")

    # 3) Portal do Holanda (funciona de qualquer país e é atualizado no dia)
    if concurso is not None:
        try:
            return _marca(_buscar_portal_holanda(concurso), "Portal do Holanda")
        except Exception as e:
            erros.append(f"Portal do Holanda: {e}")
    else:
        base: Optional[int] = None
        for funcao_base in (_buscar_deunobicho, _buscar_espelho_livre):
            try:
                n = funcao_base()
                if n:
                    base = max(base or 0, n)
            except Exception:
                continue

        if base is None:
            base = 3800

        registro = _sondar_portal(base)
        if registro is not None:
            return _marca(registro, "Portal do Holanda")
        erros.append("Portal do Holanda: não localizei o concurso mais recente")

    # 4) Espelho JSON no GitHub (pode estar atrasado)
    try:
        return _marca(_buscar_espelho(concurso), "Espelho JSON (pode estar atrasado)")
    except Exception as e:
        erros.append(f"Espelho JSON: {e}")

    # 5) deunobicho (só serve para o último concurso)
    if concurso is None:
        try:
            return _marca(_buscar_deunobicho(), "API deunobicho (pode estar atrasada)")
        except Exception as e:
            erros.append(f"API deunobicho: {e}")

    detalhes = " | ".join(erros) if erros else "nenhuma fonte configurada"
    raise RuntimeError("Nenhuma fonte de resultados respondeu. " + detalhes)


def _buscar_espelho_livre() -> Optional[int]:
    """Número do último concurso disponível no espelho JSON."""
    try:
        registro = _buscar_espelho(None)
        return registro.get("numero")
    except Exception:
        return None


def buscar_resultado(concurso: Optional[int], forcar_atualizacao: bool = False) -> Dict[str, Any]:
    """
    concurso=None busca o último resultado.
    forcar_atualizacao=True ignora o cache.
    """
    if forcar_atualizacao:
        _buscar_remoto.clear()
    return _buscar_remoto(concurso)


def buscar_ultimo_numero(forcar_atualizacao: bool = False) -> int:
    registro = buscar_resultado(None, forcar_atualizacao=forcar_atualizacao)
    numero = registro.get("numero")
    if numero is None:
        raise RuntimeError("A API não informou o número do último concurso.")
    return int(numero)


# --- Conferência ---
def calcular_premio_por_acertos(registro: Dict[str, Any], acertos: int) -> float:
    if acertos < 11 or acertos > 15:
        return 0.0
    premios = registro.get("premios") or {}
    return float(premios.get(acertos, 0.0))


def exibir_conferencia_de_jogos(
    titulo_bloco: str,
    jogos: List[List[int]],
    sorteadas: List[int],
    registro: Dict[str, Any],
    prefixo_nome: str,
    avisar_premio_ausente: bool = True,
) -> float:
    total_bloco = 0.0
    st.subheader(titulo_bloco)
    sorteadas_set = set(sorteadas)

    for idx, jogo in enumerate(jogos, start=1):
        acertos_set = set(jogo) & sorteadas_set
        qtd = len(acertos_set)
        premio = calcular_premio_por_acertos(registro, qtd)
        total_bloco += premio

        with st.container(border=True):
            st.markdown(
                f"<h3 style='text-align: center; margin-bottom: 15px;'>{prefixo_nome} {idx}</h3>",
                unsafe_allow_html=True,
            )

            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Acertos", f"{qtd}")

            with c2:
                st.markdown(
                    "<p style='font-size: 14px; margin-bottom: 6px; "
                    "color: var(--muted); text-align: center;'>Situação</p>",
                    unsafe_allow_html=True,
                )
                st.markdown(render_status(qtd >= 11), unsafe_allow_html=True)

            with c3:
                st.metric("Prêmio", formatar_moeda_br(premio))

            st.write("**Números do jogo:**")
            render_chips_com_acertos(sorted(jogo), acertos_set)

            if avisar_premio_ausente and qtd >= 11 and premio == 0.0:
                st.warning(
                    "Não consegui ler o valor do prêmio dessa faixa no retorno da fonte (veio 0)."
                )

    return total_bloco


def total_por_grupo(registro: Dict[str, Any], sorteadas: List[int], jogos: List[List[int]]) -> float:
    total = 0.0
    sset = set(sorteadas)
    for jogo in jogos:
        acertos = len(set(jogo) & sset)
        total += calcular_premio_por_acertos(registro, acertos)
    return total


def render_conferencia(
    registro: Dict[str, Any],
    usar_extras: bool,
    avisar_premio_ausente: bool = True,
) -> None:
    sorteadas = registro["dezenas"]
    numero = registro.get("numero")
    numero_txt = numero if numero is not None else "N/A"

    data_txt = "N/A"
    if registro.get("data"):
        try:
            data_txt = parse_data_concurso(registro).strftime("%d/%m/%Y")
        except Exception:
            data_txt = registro.get("data") or "N/A"

    with st.container(border=True):
        st.subheader(f"Concurso {numero_txt}")
        st.caption(f"Data: {data_txt}")
        if registro.get("fonte"):
            st.caption(f"Fonte: {registro['fonte']}")
        st.write("**Dezenas sorteadas:**")
        render_chips(sorteadas, variant="default")

    total = 0.0
    total += exibir_conferencia_de_jogos(
        titulo_bloco="Jogos Fixos",
        jogos=GAMES,
        sorteadas=sorteadas,
        registro=registro,
        prefixo_nome="Jogo",
        avisar_premio_ausente=avisar_premio_ausente,
    )

    if usar_extras:
        with st.expander("Jogos Extras", expanded=True):
            total += exibir_conferencia_de_jogos(
                titulo_bloco="Conferência dos Jogos Extras",
                jogos=EXTRA_GAMES,
                sorteadas=sorteadas,
                registro=registro,
                prefixo_nome="Jogo Extra",
                avisar_premio_ausente=avisar_premio_ausente,
            )

    with st.container(border=True):
        st.subheader("Total")
        st.metric(
            "Total ganho (somando os jogos selecionados)",
            formatar_moeda_br(total),
        )


def extrair_dezenas_de_texto(texto: str) -> List[int]:
    """
    Aceita "01 02 03 ..." ou o texto completo copiado de um site de resultados.
    """
    if not texto or not texto.strip():
        raise RuntimeError("Cole as 15 dezenas sorteadas.")

    achados = re.findall(r"\d{1,2}", texto)

    dezenas: List[int] = []
    for a in achados:
        n = int(a)
        if 1 <= n <= 25 and n not in dezenas:
            dezenas.append(n)

    if len(dezenas) < 15:
        raise RuntimeError(
            f"Encontrei apenas {len(dezenas)} dezenas válidas (1 a 25). "
            "Confira o texto colado."
        )
    if len(dezenas) > 15:
        raise RuntimeError(
            f"Encontrei {len(dezenas)} dezenas válidas. Cole apenas as 15 dezenas "
            "sorteadas, sem valores de prêmio."
        )

    return sorted(dezenas)


# --- Frequência ---
def calcular_frequencia_no_periodo(dt_ini: date, dt_fim: date) -> Tuple[Dict[int, int], int]:
    if dt_ini > dt_fim:
        raise RuntimeError("Data inicial maior que a data final.")

    freq: Dict[int, int] = {i: 0 for i in range(1, 26)}
    concursos_encontrados = 0

    try:
        ultimo_num = buscar_ultimo_numero()
    except Exception as e:
        st.error(f"Erro na busca de frequências: {e}")
        return freq, 0

    verificados = 0
    falhas_seguidas = 0

    for num in range(ultimo_num, 0, -1):
        if verificados >= LIMITE_CONCURSOS_BUSCA:
            st.warning(
                f"Limite de {LIMITE_CONCURSOS_BUSCA} concursos por busca atingido. "
                "Considere reduzir o período."
            )
            break

        verificados += 1
        try:
            registro = buscar_resultado(num)
            dt_concurso = parse_data_concurso(registro)
            falhas_seguidas = 0

            if dt_concurso < dt_ini:
                break
            if dt_ini <= dt_concurso <= dt_fim:
                for d in registro["dezenas"]:
                    freq[d] += 1
                concursos_encontrados += 1

        except Exception:
            falhas_seguidas += 1
            if falhas_seguidas >= MAX_FALHAS_SEGUIDAS:
                st.warning(
                    "A busca foi interrompida após várias falhas seguidas na fonte. "
                    "Tente novamente mais tarde."
                )
                break
            continue

    return freq, concursos_encontrados


def montar_jogo_por_frequencia(freq: Dict[int, int], qtd_dezenas: int, modo: str) -> List[int]:
    if qtd_dezenas not in (15, 16):
        raise RuntimeError("Quantidade de dezenas inválida (use 15 ou 16).")
    if not freq or all(v == 0 for v in freq.values()):
        return sorted(random.sample(range(1, 26), qtd_dezenas))

    itens = list(freq.items())
    if modo == "mais":
        itens.sort(key=lambda x: (-x[1], x[0]))
    elif modo == "menos":
        itens.sort(key=lambda x: (x[1], x[0]))
    else:
        raise RuntimeError("Modo inválido (use 'mais' ou 'menos').")

    jogo = [dez for dez, _cnt in itens[:qtd_dezenas]]
    if len(jogo) != qtd_dezenas:
        numeros_faltando = qtd_dezenas - len(jogo)
        numeros_disponiveis = [n for n in range(1, 26) if n not in jogo]
        jogo.extend(random.sample(numeros_disponiveis, numeros_faltando))
    return sorted(jogo)


def montar_jogo_combinado(freq: Dict[int, int], qtd_dezenas: int) -> List[int]:
    if qtd_dezenas not in (15, 16):
        raise RuntimeError("Quantidade de dezenas inválida (use 15 ou 16).")
    if not freq or all(v == 0 for v in freq.values()):
        return sorted(random.sample(range(1, 26), qtd_dezenas))

    itens = list(freq.items())

    itens_mais = sorted(itens, key=lambda x: (-x[1], x[0]))[: qtd_dezenas // 2]
    itens_menos = sorted(itens, key=lambda x: (x[1], x[0]))[: qtd_dezenas // 2]

    jogo_set = set()
    for dez, _ in itens_mais + itens_menos:
        jogo_set.add(dez)
        if len(jogo_set) >= qtd_dezenas:
            break

    jogo = sorted(list(jogo_set))

    if len(jogo) < qtd_dezenas:
        numeros_faltando = qtd_dezenas - len(jogo)
        numeros_disponiveis = [n for n in range(1, 26) if n not in jogo]
        jogo.extend(random.sample(numeros_disponiveis, numeros_faltando))

    return sorted(jogo)


def montar_metodo_16_9(freq: Dict[int, int]) -> Tuple[List[int], List[int]]:
    if not freq or all(v == 0 for v in freq.values()):
        todos_numeros = list(range(1, 26))
        random.shuffle(todos_numeros)
        return sorted(todos_numeros[:16]), sorted(todos_numeros[16:])

    itens = list(freq.items())
    itens.sort(key=lambda x: (-x[1], x[0]))

    mais_sorteados = [dez for dez, _ in itens[:16]]
    menos_sorteados = [dez for dez, _ in itens[-9:]]

    return sorted(mais_sorteados), sorted(menos_sorteados)


# --- TELA INICIAL DE SELEÇÃO DE TEMA ---
if "tema_selecionado" not in st.session_state:
    st.session_state["tema_selecionado"] = None

if st.session_state["tema_selecionado"] is None:
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem;">
          <h1>🎯 Lotofácil 2026</h1>
          <p style="font-size: 1.2rem; margin: 1rem 0;">Qual aparência você deseja usar?</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("☀️ Claro", type="primary", use_container_width=True):
            st.session_state["tema_selecionado"] = "Claro"
            st.rerun()
    with col2:
        if st.button("🌙 Escuro", type="primary", use_container_width=True):
            st.session_state["tema_selecionado"] = "Escuro"
            st.rerun()
    st.stop()

# --- Aplicar tema selecionado ---
modo_visual = st.session_state["tema_selecionado"]
aplicar_tema_visual(modo_visual)

# --- Header ---
st.markdown(
    """
    <div id="lf-header">
      <div class="title">Lotofácil 2026</div>
      <div class="subtitle">Conferência, histórico e sugestões de jogos</div>
      <div class="caption">Lucas - Henrique - Bruno - Sergio</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.button("Alternar Tema", key="theme_toggle_btn", help="Clique para alternar o tema"):
    st.session_state["tema_selecionado"] = "Escuro" if modo_visual == "Claro" else "Claro"
    st.rerun()

# --- Conferência ---
with st.container(border=True):
    st.subheader("Conferência do concurso")

    col1, col2 = st.columns(2)
    with col1:
        use_ultimo = st.checkbox("Último concurso", value=True)
    with col2:
        usar_extras = st.checkbox("Jogos Extras", value=False)

    concurso = st.number_input(
        "Número do concurso",
        min_value=1,
        step=1,
        value=1,
        disabled=use_ultimo,
        help="Desmarque 'Último concurso' para digitar um concurso específico.",
    )

    forcar = st.checkbox(
        "Forçar atualização (ignorar cache)",
        value=False,
        help="Use quando o app insistir em mostrar um resultado antigo.",
    )

    if st.button("Conferir", type="primary"):
        with st.spinner("Buscando dados do concurso..."):
            try:
                concurso_num = None if use_ultimo else int(concurso)
                registro = buscar_resultado(concurso_num, forcar_atualizacao=forcar)
                render_conferencia(registro, usar_extras)
            except Exception as e:
                st.error(f"Erro: {e}")
                st.info(
                    "Se todas as fontes falharem, use o **modo manual** abaixo: "
                    "cole as 15 dezenas e clique em conferir."
                )

    with st.expander("✍️ Modo manual (sem internet)", expanded=False):
        st.caption(
            "Os jogos abaixo já estão carregados. Cole as 15 dezenas sorteadas "
            "(pode colar o texto inteiro do resultado) e clique em conferir."
        )

        st.write("**Seus 4 jogos fixos:**")
        for i, jogo in enumerate(GAMES, start=1):
            st.caption(f"Jogo {i}")
            render_chips(sorted(jogo), variant="default")

        st.write("**Seus 3 jogos extras:**")
        for i, jogo in enumerate(EXTRA_GAMES, start=1):
            st.caption(f"Jogo Extra {i}")
            render_chips(sorted(jogo), variant="default")

        texto_dezenas = st.text_area(
            "Dezenas sorteadas",
            value=st.session_state.get("manual_dezenas_prefill", ""),
            placeholder="03 04 06 08 09 10 12 13 14 15 18 20 21 23 24",
            height=90,
            key="manual_dezenas",
        )

        st.caption(
            "Opcional: informe os prêmios por faixa. Se deixar em 0, "
            "o app mostra apenas os acertos."
        )

        mc1, mc2, mc3, mc4, mc5 = st.columns(5)
        with mc1:
            p11 = st.number_input("11 acertos", min_value=0.0, step=1.0, value=0.0, format="%.2f", key="p11")
        with mc2:
            p12 = st.number_input("12 acertos", min_value=0.0, step=1.0, value=0.0, format="%.2f", key="p12")
        with mc3:
            p13 = st.number_input("13 acertos", min_value=0.0, step=1.0, value=0.0, format="%.2f", key="p13")
        with mc4:
            p14 = st.number_input("14 acertos", min_value=0.0, step=1.0, value=0.0, format="%.2f", key="p14")
        with mc5:
            p15 = st.number_input("15 acertos", min_value=0.0, step=1.0, value=0.0, format="%.2f", key="p15")

        if st.button("✅ Conferir jogos com esses números"):
            try:
                dezenas_manuais = extrair_dezenas_de_texto(texto_dezenas)
                registro_manual = {
                    "numero": None if use_ultimo else int(concurso),
                    "data": "",
                    "dezenas": dezenas_manuais,
                    "premios": {
                        11: float(p11),
                        12: float(p12),
                        13: float(p13),
                        14: float(p14),
                        15: float(p15),
                    },
                    "fonte": "Modo manual",
                }
                _validar_registro(registro_manual, None)
                st.session_state["manual_dezenas_prefill"] = texto_dezenas
                render_conferencia(
                    registro_manual,
                    usar_extras=True,
                    avisar_premio_ausente=False,
                )
            except Exception as e:
                st.error(f"Erro: {e}")

# --- Histórico ---
with st.expander("📅 Histórico", expanded=False):
    c1, c2 = st.columns(2)
    with c1:
        dt_ini = st.date_input("Data inicial", value=PRIMEIRO_DIA_MES, key="hist_ini")
    with c2:
        dt_fim = st.date_input("Data final", key="hist_fim")

    st.caption("Primeiro pesquise o período. Depois selecione os dias dos **Jogos Extras**.")

    top_actions = st.columns(2)
    with top_actions[0]:
        pesquisar = st.button("Pesquisar histórico")
    with top_actions[1]:
        limpar_hist = st.button("Limpar resultados do histórico")

    if limpar_hist:
        for k in [
            "hist_dias",
            "hist_fixos",
            "hist_extras",
            "hist_extras_multiselect",
            "hist_action",
        ]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

    if pesquisar:
        if dt_ini > dt_fim:
            st.error("A **Data inicial** não pode ser maior que a **Data final**.")
        else:
            with st.spinner("Buscando histórico..."):
                try:
                    ultimo_num = buscar_ultimo_numero()

                    totais_fixos_por_dia: Dict[str, float] = {}
                    totais_extras_por_dia: Dict[str, float] = {}

                    verificados = 0
                    falhas_seguidas = 0

                    for num in range(ultimo_num, 0, -1):
                        if verificados >= LIMITE_CONCURSOS_BUSCA:
                            st.warning(
                                f"Limite de {LIMITE_CONCURSOS_BUSCA} concursos atingido. "
                                "Parando a busca."
                            )
                            break

                        verificados += 1
                        try:
                            registro = buscar_resultado(num)
                            dt_concurso = parse_data_concurso(registro)
                            falhas_seguidas = 0

                            if dt_concurso < dt_ini:
                                break
                            if dt_ini <= dt_concurso <= dt_fim:
                                sorteadas = registro["dezenas"]
                                total_fixos = total_por_grupo(registro, sorteadas, GAMES)
                                total_extras = total_por_grupo(registro, sorteadas, EXTRA_GAMES)
                                chave = dt_concurso.strftime("%d/%m/%Y")
                                totais_fixos_por_dia[chave] = (
                                    totais_fixos_por_dia.get(chave, 0.0) + total_fixos
                                )
                                totais_extras_por_dia[chave] = (
                                    totais_extras_por_dia.get(chave, 0.0) + total_extras
                                )

                        except Exception:
                            falhas_seguidas += 1
                            if falhas_seguidas >= MAX_FALHAS_SEGUIDAS:
                                st.warning(
                                    "Busca interrompida após várias falhas seguidas na fonte."
                                )
                                break
                            continue

                    dias_disponiveis = sorted(
                        totais_fixos_por_dia.keys(),
                        key=lambda x: datetime.strptime(x, "%d/%m/%Y"),
                    )

                    st.session_state["hist_dias"] = dias_disponiveis
                    st.session_state["hist_fixos"] = totais_fixos_por_dia
                    st.session_state["hist_extras"] = totais_extras_por_dia
                    st.session_state["hist_extras_multiselect"] = []
                    st.session_state["hist_action"] = None
                    st.rerun()

                except Exception as e:
                    st.error(f"Erro ao pesquisar histórico: {e}")

    if st.session_state.get("hist_dias"):
        dias = st.session_state["hist_dias"]
        fixos = st.session_state["hist_fixos"]
        extras = st.session_state["hist_extras"]
        action = st.session_state.get("hist_action")

        if action == "select_all":
            st.session_state["hist_extras_multiselect"] = list(dias)
            st.session_state["hist_action"] = None
            st.rerun()
        elif action == "clear":
            st.session_state["hist_extras_multiselect"] = []
            st.session_state["hist_action"] = None
            st.rerun()

        st.subheader("Selecionar dias com Jogos Extras")

        sel_actions = st.columns(2)
        with sel_actions[0]:
            if st.button("Marcar todos"):
                st.session_state["hist_action"] = "select_all"
                st.rerun()
        with sel_actions[1]:
            if st.button("Limpar seleção"):
                st.session_state["hist_action"] = "clear"
                st.rerun()

        selecionados = st.multiselect(
            "Marque os dias dos Jogos Extras:",
            options=dias,
            key="hist_extras_multiselect",
        )
        dias_extras_set = set(selecionados)

        st.subheader("Resultado no período")

        total_periodo = 0.0
        cols_per_row = 2
        cols = st.columns(cols_per_row)

        for i, dia in enumerate(dias):
            total_fixos = fixos.get(dia, 0.0)
            total_extras = extras.get(dia, 0.0) if dia in dias_extras_set else 0.0
            custo_extras = (
                (VALOR_JOGO_EXTRA * QTD_JOGOS_EXTRAS_DIA) if dia in dias_extras_set else 0.0
            )

            total_dia_bruto = total_fixos + total_extras
            total_dia_liquido = total_dia_bruto - custo_extras
            total_periodo += total_dia_liquido

            col = cols[i % cols_per_row]
            with col:
                with st.container(border=True):
                    left, right = st.columns([1.2, 1])
                    with left:
                        st.markdown(f"### {dia}")
                        st.caption("Extras: ✅" if dia in dias_extras_set else "Extras: —")
                    with right:
                        st.metric("Total do dia (líquido)", formatar_moeda_br(total_dia_liquido))

                    det1, det2 = st.columns(2)
                    with det1:
                        st.caption(f"Fixos: {formatar_moeda_br(total_fixos)}")
                        st.caption(f"Custo extras: {formatar_moeda_br(custo_extras)}")
                    with det2:
                        st.caption(f"Extras (prêmios): {formatar_moeda_br(total_extras)}")
                        st.caption(f"Bruto: {formatar_moeda_br(total_dia_bruto)}")

            if (i + 1) % cols_per_row == 0 and (i + 1) < len(dias):
                cols = st.columns(cols_per_row)

        st.subheader("Total no período")
        st.metric("Total (líquido)", formatar_moeda_br(total_periodo))

# --- Sugestão de jogos ---
with st.expander("📊 Sugestão de jogos", expanded=False):
    a1, a2 = st.columns(2)
    with a1:
        analise_ini = st.date_input("Data inicial", value=PRIMEIRO_DIA_MES, key="analise_ini")
    with a2:
        analise_fim = st.date_input("Data final", key="analise_fim")

    qtd_dezenas = st.radio("Quantidade de dezenas", options=[15, 16], horizontal=True)

    if st.button("Gerar jogos sugeridos"):
        if analise_ini > analise_fim:
            st.error("A **Data inicial** não pode ser maior que a **Data final**.")
        else:
            with st.spinner("Lendo concursos do período e calculando frequências..."):
                try:
                    freq, concursos_encontrados = calcular_frequencia_no_periodo(
                        analise_ini, analise_fim
                    )

                    if concursos_encontrados == 0:
                        st.warning("Não encontrei concursos dentro do período selecionado.")
                    else:
                        with st.container(border=True):
                            st.subheader("Resumo da análise")
                            periodo_txt = (
                                f"{analise_ini.strftime('%d/%m/%Y')} a "
                                f"{analise_fim.strftime('%d/%m/%Y')}"
                            )
                            st.markdown(
                                f'<div class="small-muted"><b>Período:</b> {periodo_txt}</div>',
                                unsafe_allow_html=True,
                            )
                            c1, c2 = st.columns(2)
                            with c1:
                                st.metric("Quantidade de Concursos", f"{concursos_encontrados}")
                            with c2:
                                st.metric("Jogos", f"{qtd_dezenas} dezenas")

                        jogo_mais = montar_jogo_por_frequencia(
                            freq, qtd_dezenas=qtd_dezenas, modo="mais"
                        )
                        jogo_menos = montar_jogo_por_frequencia(
                            freq, qtd_dezenas=qtd_dezenas, modo="menos"
                        )
                        jogo_combinado = montar_jogo_combinado(freq, qtd_dezenas=qtd_dezenas)

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            with st.container(border=True):
                                st.subheader("Mais sorteados")
                                render_chips(jogo_mais, variant="ok")
                        with col2:
                            with st.container(border=True):
                                st.subheader("Menos sorteados")
                                render_chips(jogo_menos, variant="bad")
                        with col3:
                            with st.container(border=True):
                                st.subheader("Combinado")
                                render_chips(jogo_combinado, variant="combinado")

                except Exception as e:
                    st.error(f"Erro na análise: {e}")

    # --- MÉTODO 16/9 ---
    st.markdown("---")
    st.subheader("🎯 Método 16/9")

    if st.button("Gerar Método 16/9"):
        if analise_ini > analise_fim:
            st.error("A **Data inicial** não pode ser maior que a **Data final**.")
        else:
            with st.spinner("Calculando Método 16/9..."):
                try:
                    freq, concursos_encontrados = calcular_frequencia_no_periodo(
                        analise_ini, analise_fim
                    )

                    if concursos_encontrados == 0:
                        st.warning("Não encontrei concursos dentro do período selecionado.")
                    else:
                        mais_sorteados, menos_sorteados = montar_metodo_16_9(freq)

                        st.markdown("""
                        **Como funciona:**
                        - **16 números mais sorteados** (azul): Maior probabilidade histórica
                        - **9 números menos sorteados** (laranja): Podem "sair da seca"
                        """)

                        col1, col2 = st.columns(2)
                        with col1:
                            with st.container(border=True):
                                st.subheader("16 Mais Sorteados")
                                st.caption(
                                    f"Período: {analise_ini.strftime('%d/%m/%Y')} a "
                                    f"{analise_fim.strftime('%d/%m/%Y')}"
                                )
                                render_chips(mais_sorteados, variant="metodo-mais")
                        with col2:
                            with st.container(border=True):
                                st.subheader("9 Menos Sorteados")
                                st.caption(
                                    f"Período: {analise_ini.strftime('%d/%m/%Y')} a "
                                    f"{analise_fim.strftime('%d/%m/%Y')}"
                                )
                                render_chips(menos_sorteados, variant="metodo-menos")

                        st.markdown("---")
                        col_stats1, col_stats2 = st.columns(2)
                        with col_stats1:
                            st.metric("Total de números", "25")
                            st.caption("16 + 9 = 25 números")
                        with col_stats2:
                            st.metric("Cobertura", "100%")
                            st.caption("Cobre todos os 25 números da Lotofácil")

                except Exception as e:
                    st.error(f"Erro no Método 16/9: {e}")
