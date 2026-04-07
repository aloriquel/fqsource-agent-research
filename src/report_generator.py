import requests
import json
from config import GEMINI_API_KEY, REPORT_LANGUAGE

class ReportGenerator:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        # Use v1beta and gemini-2.5-flash (confirmed available via browser)
        self.model_name = "models/gemini-2.5-flash"
        self.url = f"https://generativelanguage.googleapis.com/v1beta/{self.model_name}:generateContent?key={self.api_key}"
        print(f"Using Gemini URL: {self.url.split('?')[0]}?key=HIDDEN")

    def generate_report(self, search_results):
        """Synthesize search results into a 1-page structured report using REST API."""
        if not self.api_key or self.api_key == "YOUR_GEMINI_API_KEY_HERE":
            return self._generate_fallback_report(search_results)

        prompt = f"""
        Actúa como un analista de mercado experto para la startup 'Duale' (www.duale.es).
        Duale es un copilot de IA para FP Dual que ayuda a la inclusión de alumnos con NEE (Necesidades Educativas Especiales).
        
        A partir de los siguientes resultados de búsqueda REALES de esta semana (que incluyen el contenido extraído de las webs), redacta un informe de 1 página bien organizado en HTML.
        
        Resultados de búsqueda (Contenido extraído):
        {search_results}
        
        El informe debe ser EXTREMADAMENTE ESPECÍFICO. No acepto generalidades.
        Si mencionas un competidor, di qué está haciendo. Si mencionas una ayuda, di el nombre, plazo y cuantía si aparece.
        Si mencionas una noticia, di la fecha y el medio.
        
        Estructura:
        1. COMPETIDORES (Nuevos o movimientos detectados).
        2. TENDENCIAS Y NOTICIAS RECIENTES (FP, IA en inclusión).
        3. AYUDAS Y FINANCIACIÓN (Convocatorias abiertas, BOE, diarios oficiales, NextGen).
        4. PROYECTOS PÚBLICOS Y LICITACIONES (Ministerio, Consejerías).
        Actúa como un Senior Sourcing Analyst y Community Manager de 'FQ Source' (www.fqsource.com), una firma automatizada para captación de leads y sourcing en el sector industrial B2B.
        
        A partir de los siguientes resultados de búsqueda web de esta semana:
        {search_results}
        
        Redacta un informe ejecutivo interno (Executive Summary) de máximo 1 página en HTML. 
        Este informe será leído por la directiva de FQ Source para entender tendencias en supply chain y B2B procurement. El tono deber ser industrial, pragmático y muy orientado a operaciones y ventas institucionales.
        
        REQUISITOS DEL INFORME:
        - Exclusivamente el cuerpo en HTML (sin html ni body).
        - No inventes datos. Usa SOLO la información proporcionada.
        - Estructura sugerida:
          1. <h2>Tecnología en Procurement y Sourcing</h2> (nuevos softwares, tendencias logísticas).
          2. <h2>Oportunidades Industriales B2B</h2> (estado del sector industrial que sirva para leads).
          3. <h2>Impacto para FQ Source</h2>.
        - Usa listas (<ul><li>) para resumir puntos clave y pon en negrita nombres de empresas o eventos.
        - INCLUYE SIEMPRE UN ENLACE a la noticia original. Para los enlaces crudos usa: <a href="ENLACE" target="_blank">[Fuente]</a>.
        """
        
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2
            }
        }
        
        try:
            print("Generating report via Gemini REST API...")
            response = requests.post(self.url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            # Extract text from response
            if "candidates" in data and len(data["candidates"]) > 0:
                html_report = data["candidates"][0]["content"]["parts"][0]["text"]
                return html_report.replace("```html", "").replace("```", "").strip()
            else:
                print("No candidates found in Gemini response.")
                return self._generate_fallback_report(search_results)
                
        except Exception as e:
            print(f"Error generating report with Gemini REST API: {e}")
            return self._generate_fallback_report(search_results)

    def generate_linkedin_post(self, search_results):
        """Generate a LinkedIn newsletter post from the search results."""
        if not self.api_key or self.api_key == "YOUR_GEMINI_API_KEY_HERE":
            return "No se pudo generar el post de LinkedIn porque la API de Gemini no está configurada."

        prompt = f"""
        Actúa como el Community Manager de 'FQ Source' (www.fqsource.com).
        
        A partir de los siguientes resultados de búsqueda de esta semana, redacta un POST DE LINKEDIN brillante, estilo "Newsletter Semanal de Sourcing Industrial" que resuma la actualidad de compras y logística B2B.
        
        Resultados de búsqueda:
        {search_results}
        
        Instrucciones para el POST:
        - Tono: Industrial, pragmático, enfocado en eficiencia de costes corporativos.
        - Estructura: 
          1. Un "gancho" inicial sobre el panorama industrial.
          2. Tres viñetas (bullets) con los insights más importantes de la semana (B2B, tecnología de cadena de suministro).
          3. Reflexión final sobre cómo FQ Source puede modernizar y optimizar esos procesos de captación industrial.
          4. Llamada a la acción (CTA) a visitar fqsource.com.
        - Formato optimizado para leer rápido.
        - Hashtags: #Procurement #Sourcing #B2B #Logística #FQSource #SupplyChain
        - Idioma: Español.
        """
        
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2
            }
        }
        
        try:
            print("Generating LinkedIn post via Gemini REST API...")
            response = requests.post(self.url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            if "candidates" in data and len(data["candidates"]) > 0:
                post_text = data["candidates"][0]["content"]["parts"][0]["text"]
                return post_text.strip()
            else:
                return "Error: No se encontró contenido en la respuesta de Gemini."
        except Exception as e:
            print(f"Error generating LinkedIn post: {e}")
            return f"Error: {e}"

    def _generate_fallback_report(self, search_results):
        """Simple fallback if Gemini is not available."""
        html = "<h1>Informe Semanal de Mercado - Duale</h1>"
        html += "<p>Nota: Este es un informe simplificado (Error en Gemini API o clave no configurada).</p>"
        for query, urls in search_results.items():
            html += f"<h3>{query}</h3><ul>"
            for url in urls:
                html += f"<li><a href='{url}'>{url}</a></li>"
            html += "</ul>"
        return html
