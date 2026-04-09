import requests
import time
from config import GROQ_API_KEY, REPORT_LANGUAGE

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

# === COMPANY CONTEXT ===
# FQ Source (www.fqsource.com) is an AI Agent for Industrial B2B Procurement.
# Tagline: "Sourcing your factory tech projects with autonomous AI agents"
# Core product: Qualifies procurement needs, discovers specialized industrial suppliers,
# and launches RFQ (Request for Quotation) projects autonomously.
# Target customers: Industrial buyers / factory technology procurement teams
# Verticals: Robotics, automation, cybersecurity (industrial), additive manufacturing,
#            factory tech broadly — complex technical solutions
# Geography: Multi-language (ES, EN, FR, DE, IT, PL, ZH, JA, HI, AR) — international ambition
# Key differentiators:
#   - Fully autonomous AI agents (not just a directory or marketplace)
#   - Handles complex technical specifications for industrial verticals
#   - Faster, cheaper, smarter than traditional procurement consulting
# Competitors: Traditional procurement consulting firms, supplier directories (Thomasnet, Alibaba B2B),
#              emerging AI procurement tools, platforms like Scoutbee, Zip, Coupa (enterprise)
# Key market signals to monitor:
#   - Digital procurement platform launches and M&A
#   - Industrial automation and factory tech investment trends
#   - AI in supply chain / procurement tools (competitors)
#   - European industrial policy (PERTE, Industria 4.0, nearshoring)
#   - Major industrial companies announcing new sourcing initiatives
#   - Logistics disruptions affecting supply chain decisions

COMPANY_CONTEXT = """
CONTEXTO DE EMPRESA:
FQ Source (www.fqsource.com) es un agente de IA para Procurement Industrial B2B.
- PRODUCTO: Agentes de IA autónomos que cualifican necesidades de compra, descubren proveedores industriales especializados y lanzan proyectos de RFQ (petición de oferta). Todo en un proceso integrado. Slogan: "Faster. Cheaper. Smarter."
- VERTICALES: Robótica, automatización industrial, ciberseguridad industrial, fabricación aditiva, tecnología de fábrica en general. Soluciones técnicas complejas.
- CLIENTES: Compradores industriales (industrial buyers), responsables de compras en empresas manufactureras y de tecnología de fábrica. Mercado internacional (ES, EN, FR, DE, IT, PL, ZH, JA).
- DIFERENCIADORES: Agentes completamente autónomos (no solo directorio). Maneja especificaciones técnicas complejas. Más rápido y barato que consultoría de procurement tradicional.
- COMPETIDORES: Consultoras de procurement tradicionales, directorios de proveedores (Thomasnet, Alibaba B2B), plataformas enterprise (Coupa, Zip, SAP Ariba), herramientas IA emergentes (Scoutbee, Pactum).
- ETAPA: Startup en fase de tracción, con ambición de expansión internacional. Buscando primeros clientes industriales de referencia.
"""


def _compact_results(search_results, max_items_per_query=3, max_title_chars=120):
    """Serialize search results compactly to keep prompt size under API limits."""
    lines = []
    for query, items in search_results.items():
        lines.append(f"[{query}]")
        for item in items[:max_items_per_query]:
            content = item.get("content", "")
            # Extract just the title line (first line) and the URL
            parts = content.split("\n")
            title = parts[0][:max_title_chars] if parts else ""
            url = item.get("url", "")[:200]
            lines.append(f"  - {title} | {url}")
    return "\n".join(lines)


def _call_groq(prompt, max_retries=4):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 4096
    }
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Groq API call attempt {attempt}/{max_retries}...")
            r = requests.post(GROQ_URL, json=payload, headers=headers, timeout=60)
            if r.status_code == 429:
                wait = 15 * attempt
                print(f"Rate limit. Waiting {wait}s...")
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            text = data["choices"][0]["message"]["content"]
            return text.replace("```html", "").replace("```", "").strip()
        except Exception as e:
            print(f"Error on attempt {attempt}: {e}")
            time.sleep(5)
    return None


class ReportGenerator:
    def generate_report(self, search_results):
        prompt = f"""Eres el analista de inteligencia de mercado de FQ Source. Tienes acceso al siguiente contexto de empresa:

{COMPANY_CONTEXT}

A partir de los siguientes resultados de búsqueda de esta semana:
{_compact_results(search_results)}

Redacta un informe de inteligencia semanal en HTML puro (sin <html> ni <body>).
El informe debe ser ESPECÍFICO, INDUSTRIAL y ACCIONABLE. Con nombres de empresas reales, tecnologías concretas, cifras.

ESTRUCTURA OBLIGATORIA:

<h2>🤖 Tecnología en Procurement y Sourcing Industrial</h2>
Nuevas herramientas de IA para compras industriales, plataformas de e-procurement, automatización supply chain.
¿Algún competidor (Scoutbee, Pactum, Coupa, Zip, SAP Ariba) ha lanzado algo nuevo? ¿Hay nuevas startups en procurement IA?
Menciona: nombre de la herramienta, empresa, funcionalidad clave y qué implica para FQ Source.

<h2>🏭 Industria y Oportunidades B2B</h2>
¿Qué sectores industriales están en expansión o necesitan modernizar su sourcing?
Empresas industriales que han anunciado nuevas plantas, expansiones, contratos de suministro importantes.
Nearshoring/reshoring de industria a Europa o España — alta oportunidad de nuevos clientes.
Menciona empresas concretas, sectores y geografías.

<h2>📦 Supply Chain y Logística</h2>
Disrupciones o cambios en cadenas de suministro globales que afectan a compradores industriales.
Nuevos proveedores especializados o clústeres industriales relevantes.

<h2>🌍 Política Industrial y Regulación</h2>
Programas PERTE, Industria 4.0, fondos europeos para modernización industrial, digitalización de compras.
Estas son OPORTUNIDADES para que FQ Source se posicione como solución subvencionable.

<h2>🎯 Señales de Mercado y Oportunidades para FQ Source</h2>
3-5 acciones concretas: empresas a contactar, programas a los que presentarse, tendencias a explotar.

REGLAS DE FORMATO:
- Usa <ul><li> para bullets. Pon en <strong> nombres de empresas, plataformas y tecnologías clave.
- Incluye el enlace fuente: <a href="URL" target="_blank">[Fuente]</a>
- Si no hay datos para una sección: <p><em>Sin noticias relevantes esta semana.</em></p>
- Idioma: Español."""

        result = _call_groq(prompt)
        if result:
            return result
        return self._fallback(search_results)

    def generate_linkedin_post(self, search_results):
        prompt = f"""Eres el Community Manager de FQ Source (www.fqsource.com), agente de IA para procurement industrial B2B.

{COMPANY_CONTEXT}

Basándote en estos resultados de búsqueda de esta semana:
{_compact_results(search_results)}

Redacta un post de LinkedIn semanal de máximo 300 palabras. Público: responsables de compras industriales, directores de supply chain, C-Levels de empresas manufactureras y de tecnología de fábrica.

Estructura:
1. Dato o tendencia industrial de la semana que genere urgencia o curiosidad (cifra, disrupción, innovación).
2. 3 señales clave del mercado de procurement/sourcing (con nombres y datos concretos).
3. Conexión con el valor de FQ Source: agentes IA que hacen el sourcing complejo más rápido y barato.
4. CTA: comentar o visitar fqsource.com.

Tono: Industrial, pragmático, orientado a la eficiencia operativa. Autoridad sectorial. Sin ser vendedor.
Hashtags: #Procurement #Sourcing #B2B #SupplyChain #FQSource #IndustrialAI #Automatización
Idioma: Español."""

        result = _call_groq(prompt)
        return result or "Post no disponible esta semana."

    def _fallback(self, search_results):
        html = "<h1>Informe FQ Source — Datos Recopilados</h1>"
        html += "<p><em>El motor de IA no pudo conectar esta semana. Aquí están los datos en bruto:</em></p>"
        for query, items in search_results.items():
            html += f"<h3>🔍 {query}</h3><ul>"
            for item in items:
                if isinstance(item, dict):
                    url = item.get('url', '#')
                    content = item.get('content', '')[:300]
                    html += f"<li><a href='{url}' target='_blank'>[Fuente]</a> — {content}</li>"
            html += "</ul>"
        return html
