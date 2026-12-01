from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "documentacion"
EVIDENCE_DIR = DOC_DIR / "evidencias"
DOCX_PATH = ROOT / "Tiresis_cierre_proyecto.docx"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

APP_URL = "https://tiresis-web-production.up.railway.app"
REPO_URL = "https://github.com/Genokiller05/Tiresis-Final"
COMMIT_SHA = "7a0eda6ab253936f4d7b53cc8b2a7c81e24fe518"
COMMIT_URL = f"{REPO_URL}/commit/{COMMIT_SHA}"
TAG_NAME = "v1.0.0-demo"
TAG_URL = f"{REPO_URL}/tree/{TAG_NAME}"
RAILWAY_PROJECT = "https://railway.com/project/097345e1-f912-452a-af9e-7d8aa810f8db"
RAILWAY_DB = RAILWAY_PROJECT + "/service/6134c687-0f9f-4b74-834a-69f64f5762b3"
RAILWAY_DEPLOYMENT = RAILWAY_PROJECT + "/service/87ce23e6-0bfa-4c21-a583-241d9476cfdb?id=65659f6c-2dd3-4825-aaf7-e0d5cf82e9e9"


def font(size, bold=False):
    filename = "arialbd.ttf" if bold else "arial.ttf"
    path = Path("C:/Windows/Fonts") / filename
    return ImageFont.truetype(str(path), size)


def rounded(draw, box, fill, outline=None, radius=22, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def create_architecture():
    img = Image.new("RGB", (1800, 1000), "#f5f7fb")
    d = ImageDraw.Draw(img)
    title = font(54, True)
    body = font(28)
    small = font(24)
    d.text((90, 55), "Arquitectura desplegada de TIRESIS", fill="#0b1f3a", font=title)
    boxes = [
        ((80, 270, 410, 640), "Cliente web", "Navegador moderno\nHTTPS público\nAngular 20"),
        ((550, 210, 1120, 700), "Railway · tiresis-web", "Contenedor Docker\nNode.js 24 Alpine\nExpress + API REST\nAngular estático\nPuerto 8080"),
        ((1270, 270, 1710, 640), "PostgreSQL 18", "Red privada Railway\n15 tablas\nVolumen administrado\nDATABASE_URL privada")
    ]
    colors = ["#e7f0ff", "#dcecff", "#e5f7ef"]
    outlines = ["#2463eb", "#1d4ed8", "#138a5b"]
    for (box, heading, lines), fill, outline in zip(boxes, colors, outlines):
        rounded(d, box, fill, outline, 28, 4)
        d.text((box[0]+35, box[1]+35), heading, fill="#0b1f3a", font=font(34, True))
        d.multiline_text((box[0]+35, box[1]+105), lines, fill="#24364b", font=body, spacing=16)
    for x1, x2, y in [(410, 550, 455), (1120, 1270, 455)]:
        d.line((x1+15, y, x2-25, y), fill="#35577a", width=8)
        d.polygon([(x2-25, y-18), (x2+5, y), (x2-25, y+18)], fill="#35577a")
    d.text((430, 405), "HTTPS", fill="#35577a", font=small)
    d.text((1138, 390), "TCP privado", fill="#35577a", font=small)
    rounded(d, (220, 790, 1580, 920), "#fff4de", "#d99b23", 20, 3)
    d.text((260, 815), "Límite del demo", fill="#8a5600", font=font(30, True))
    d.text((260, 860), "Los archivos cargados viven en el contenedor y pueden perderse al redesplegar; producción requiere almacenamiento persistente.", fill="#674818", font=small)
    img.save(EVIDENCE_DIR / "E05_arquitectura_desplegada.png")


def create_validation_panel():
    img = Image.new("RGB", (1800, 1100), "#071426")
    d = ImageDraw.Draw(img)
    d.text((90, 60), "Evidencia de validación · 30/11/2026", fill="white", font=font(54, True))
    rows = [
        ("Compilación Angular de producción", "APROBADO", "Bundle generado · 1.91 MB"),
        ("Pruebas unitarias web", "APROBADO", "12 archivos · 13/13 pruebas"),
        ("API local", "APROBADO", "Admin, guardias, reportes, entradas, edificios y cámaras"),
        ("API remota en Railway", "APROBADO", "Alta, cambio, consulta y eliminación; limpieza posterior"),
        ("Esquema PostgreSQL", "APROBADO", "Migración idempotente · 15 tablas"),
        ("Despliegue Railway", "SUCCESS", "65659f6c-2dd3-4825-aaf7-e0d5cf82e9e9"),
    ]
    y = 175
    for name, state, detail in rows:
        rounded(d, (85, y, 1715, y+125), "#102846", "#2b527a", 18, 2)
        rounded(d, (1120, y+24, 1460, y+78), "#dff7e9", "#2eb36d", 14, 2)
        d.text((120, y+24), name, fill="#f2f6fb", font=font(30, True))
        d.text((1145, y+34), state, fill="#0b6b3b", font=font(24, True))
        d.text((120, y+75), detail, fill="#b8cce2", font=font(23))
        y += 142
    d.text((90, 1030), "Fuentes: salidas de ng build, ng test, test:api, test:remote y Railway CLI.", fill="#91acc9", font=font(23))
    img.save(EVIDENCE_DIR / "E06_validaciones.png")


def create_railway_panel():
    img = Image.new("RGB", (1800, 1000), "#0d0f14")
    d = ImageDraw.Draw(img)
    d.text((90, 65), "Railway · estado del despliegue", fill="white", font=font(54, True))
    rounded(d, (90, 170, 1710, 835), "#171a22", "#363b49", 26, 3)
    fields = [
        ("Proyecto", "Tiresis-Final"),
        ("Entorno", "production"),
        ("Servicio web", "tiresis-web · Online"),
        ("Base de datos", "Postgres · Online"),
        ("Despliegue", "65659f6c-2dd3-4825-aaf7-e0d5cf82e9e9"),
        ("Estado final", "SUCCESS"),
        ("Región", "iad"),
        ("Dominio", "tiresis-web-production.up.railway.app"),
    ]
    y = 220
    for key, value in fields:
        d.text((150, y), key, fill="#a7b0c0", font=font(27, True))
        color = "#55d98b" if "Online" in value or value == "SUCCESS" else "#f3f5f8"
        d.text((520, y), value, fill=color, font=font(28))
        d.line((150, y+48, 1640, y+48), fill="#2d323d", width=2)
        y += 72
    d.text((90, 905), "Registro consultado con Railway CLI 5.71.1. Las credenciales de infraestructura no se publican.", fill="#9da6b6", font=font(24))
    img.save(EVIDENCE_DIR / "E07_railway_success.png")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)


def shade_cell(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), color)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr, fld_char2])


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    relationship_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    run_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    run_pr.extend([color, underline])
    run.append(run_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_toc(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Actualice la tabla de contenido con Ctrl+A y F9."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.5)
    add_page_number(section.header.paragraphs[0])

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 2
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Inches(0.5)

    for name, size, bold in [("Title", 16, True), ("Heading 1", 14, True), ("Heading 2", 12, True), ("Heading 3", 12, True)]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.line_spacing = 2
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(0)
        style.paragraph_format.first_line_indent = Inches(0)
    doc.styles["Heading 1"].paragraph_format.page_break_before = True

    if "Caption APA" not in [s.name for s in doc.styles]:
        cap = doc.styles.add_style("Caption APA", WD_STYLE_TYPE.PARAGRAPH)
        cap.font.name = "Times New Roman"
        cap.font.size = Pt(10)
        cap.paragraph_format.line_spacing = 1
        cap.paragraph_format.space_after = Pt(8)
        cap.paragraph_format.first_line_indent = Inches(0)


def body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.line_spacing = 2
    p.add_run(text)
    return p


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    set_repeat_table_header(t.rows[0])
    for i, header in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = header
        shade_cell(cell, "D9EAF7")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Times New Roman"
            run.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            for p in cells[i].paragraphs:
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.first_line_indent = Inches(0)
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)
    if widths:
        for row in t.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def figure(doc, path, number, title, note):
    p = doc.add_paragraph(style="Caption APA")
    r = p.add_run(f"Figura {number}")
    r.bold = True
    p.add_run(f"\n{title}").italic = True
    image_p = doc.add_paragraph()
    image_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_p.paragraph_format.first_line_indent = Inches(0)
    image_p.add_run().add_picture(str(path), width=Inches(6.4))
    note_p = doc.add_paragraph(style="Caption APA")
    note_p.add_run("Nota. ").italic = True
    note_p.add_run(note)


def add_link_line(doc, label, url):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.line_spacing = 1.5
    p.add_run(label + ": ").bold = True
    add_hyperlink(p, url, url)


def build_document():
    doc = Document()
    configure_document(doc)
    doc.core_properties.title = "TIRESIS: Documento de cierre del proyecto"
    doc.core_properties.subject = "Infraestructura, liberación, inventario y cierre formal"
    doc.core_properties.author = "Equipo TIRESIS"
    doc.core_properties.keywords = "TIRESIS, Railway, PostgreSQL, cierre de proyecto, APA 7"

    # Portada APA 7 para trabajo estudiantil.
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    p.add_run("TIRESIS\nDocumento de cierre del proyecto").bold = True
    p.runs[0].font.size = Pt(16)
    for text in [
        "Solis Baas Diego Alberto",
        "Rodríguez Rangel Yael",
        "López Pech Ricardo Andre",
        "Trinidad Eunice Perera Santoyo",
        "Universidad Tecnológica Metropolitana",
        "Formulación de Proyectos de TI · Grupo 7-A",
        "Docente: Carlos Omar Chab Lara",
        "30 de noviembre de 2026",
    ]:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)

    doc.add_page_break()
    h = doc.add_heading("Resumen", level=1)
    h.paragraph_format.page_break_before = False
    body(doc, "Este documento formaliza el cierre del proyecto TIRESIS y conserva la estructura solicitada en la tarea de cierre: definición y justificación de infraestructura, plan de liberación, inventario de entregables y cierre formal. La versión demostrativa fue migrada a PostgreSQL 18 y desplegada en Railway mediante un contenedor Docker que integra la aplicación Angular y la API Express. Se validaron la compilación de producción, trece pruebas unitarias, la migración idempotente de quince tablas y operaciones remotas de alta, consulta, modificación y eliminación sobre los módulos administrativos. También se documentan costos, continuidad, recuperación, credenciales de demostración, enlaces de acceso y evidencias visuales. El resultado es funcional para demostración académica. No obstante, antes de tratar información real deben implementarse autenticación robusta, cifrado de contraseñas, almacenamiento persistente de archivos, respaldos probados y pruebas de carga y seguridad.")
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0)
    p.add_run("Palabras clave: ").italic = True
    p.add_run("TIRESIS, PostgreSQL, Railway, despliegue, cierre de proyecto, administración de seguridad.")

    doc.add_heading("Contenido", level=1)
    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.first_line_indent = Inches(0)
    add_toc(toc_p)

    doc.add_heading("Introducción y alcance del cierre", level=1)
    body(doc, "TIRESIS es una solución de vigilancia y administración de accesos orientada a empresas y conjuntos residenciales. La entrega consolidada contempla una interfaz web administrativa, una API REST y una base de datos relacional. El cierre se realizó sobre el repositorio proporcionado por el equipo y se concentró en el apartado web del administrador, de acuerdo con la prioridad indicada para la demostración.")
    body(doc, "La evidencia de aceptación corresponde a una demostración técnica del 30 de noviembre de 2026. La verificación automatizada cubrió administradores, guardias, reportes, entradas y salidas, edificios y cámaras. Las aplicaciones móviles permanecen en el repositorio como artefactos heredados, pero no formaron parte del despliegue ni de la aceptación final descrita aquí.")
    table(doc, ["Elemento", "Resultado del cierre"], [
        ("Aplicación web", "Disponible públicamente por HTTPS en Railway."),
        ("API", "Integrada en el mismo servicio; endpoints bajo /api."),
        ("Base de datos", "PostgreSQL 18 en red privada de Railway; 15 tablas."),
        ("Versión", f"Commit {COMMIT_SHA[:7]} y etiqueta {TAG_NAME}."),
        ("Nivel de uso", "Demo académico funcional; no aprobado para datos sensibles reales."),
    ], [1.6, 4.7])

    doc.add_heading("A. Definición y justificación de infraestructura", level=1)
    doc.add_heading("A.1 Modelo seleccionado", level=2)
    body(doc, "Se seleccionó una infraestructura en nube administrada en Railway. Esta opción evita inversión inicial en servidores, simplifica el acceso remoto al demo, proporciona un dominio HTTPS y mantiene la base de datos en una red privada dentro del mismo proyecto. El modelo responde al alcance académico y al número reducido de usuarios concurrentes previsto. No se eligió infraestructura local porque exigiría energía, conectividad pública, certificados, monitoreo y operación continua a cargo del equipo. Tampoco se justificó un modelo híbrido para esta fase, ya que no existe un sistema local obligatorio con el cual integrarse.")
    body(doc, "El servicio web usa una imagen Docker reproducible con Node.js 24 Alpine. En el mismo proceso se entregan los archivos estáticos de Angular y la API Express. La API se conecta a PostgreSQL mediante DATABASE_URL; la cadena se administra como variable privada y no se publica. La configuración de producción sustituye la URL local por /api para evitar dependencias de localhost.")
    figure(doc, EVIDENCE_DIR / "E05_arquitectura_desplegada.png", 1, "Arquitectura lógica desplegada en Railway", "Elaboración propia a partir del despliegue verificado. La base de datos no se expone públicamente.")

    doc.add_heading("A.2 Componentes y especificaciones mínimas", level=2)
    table(doc, ["Capa", "Configuración actual", "Mínimo o recomendación"], [
        ("Cliente", "Aplicación Angular servida por HTTPS", "Equipo con 4 GB RAM, navegador vigente, resolución 1366×768 o mayor."),
        ("Conectividad", "Internet público hacia Railway", "5 Mbps de subida por dispositivo; 20 Mbps compartidos para cuatro puestos."),
        ("Servicio web", "Docker; Node.js 24 Alpine; Express; puerto 8080", "1 vCPU y 1 GB RAM para el demo; ampliar según medición de carga."),
        ("Base de datos", "PostgreSQL 18 administrado", "Volumen de 500 MB inicial; monitorear crecimiento y conexiones."),
        ("Sistema operativo", "Linux Alpine en contenedor", "Imagen reproducible definida en seguridad/Dockerfile."),
        ("Herramientas", "Node 24.8.0, npm 11.10.1, Railway CLI 5.71.1", "Versiones fijadas o compatibles y controladas en el repositorio."),
    ], [1.35, 2.35, 2.6])

    doc.add_heading("A.3 Capacidad, disponibilidad y restricciones", level=2)
    body(doc, "El escenario de referencia considera veinte cuentas registradas, quince guardias, cuatro supervisores y un administrador, con hasta diez usuarios concurrentes. Para una carga estimada de 120 reportes diarios y una fotografía promedio de 1 MB por reporte, el flujo bruto podría aproximarse a 3.6 GB por mes. Esta cifra es una previsión, no una medición de producción.")
    bullet(doc, "La instancia utiliza una sola réplica; una actualización o fallo puede causar una interrupción breve.")
    bullet(doc, "Las fotografías se guardan actualmente en el sistema de archivos del contenedor. Ese almacenamiento es efímero y puede perderse en un redespliegue.")
    bullet(doc, "Stripe no está configurado; el módulo de pagos queda fuera de la aceptación funcional.")
    bullet(doc, "La autenticación y el encabezado x-admin-id son deliberadamente simples para el demo y no deben usarse con datos reales.")

    doc.add_heading("A.4 Respaldo y recuperación ante desastres", level=2)
    body(doc, "PostgreSQL permite respaldos lógicos con pg_dump y recuperación mediante pg_restore. Railway también ofrece respaldos de volúmenes según el plan y la configuración del proyecto. Para la entrega se define una política objetivo; no se afirma que exista una restauración periódica medida porque esa prueba no fue ejecutada (PostgreSQL Global Development Group, 2026; Railway, 2026a).")
    table(doc, ["Control", "Política objetivo", "Estado al cierre"], [
        ("Respaldo lógico", "pg_dump diario cifrado en almacenamiento externo; retención 7 diarios y 4 semanales.", "Recomendado; automatización pendiente."),
        ("Respaldo previo a liberar", "Exportación manual antes de migraciones destructivas.", "Obligatorio en futuras liberaciones."),
        ("Prueba de restauración", "Mensual en una base aislada.", "Pendiente."),
        ("RPO", "24 horas.", "Objetivo, no medido."),
        ("RTO", "60 minutos.", "Objetivo, no medido."),
        ("Archivos", "Mover evidencias a S3/R2/Blob o volumen persistente.", "Pendiente; riesgo aceptado para demo."),
    ], [1.35, 3.35, 1.6])

    doc.add_heading("A.5 Costos CAPEX y OPEX", level=2)
    body(doc, "El CAPEX de infraestructura es cero porque no se adquirieron servidores ni licencias perpetuas. Railway cobra por uso y ofrece un plan Hobby con un mínimo mensual de USD 5 que incluye USD 5 de consumo; la prueba inicial incluye crédito temporal. CPU, memoria, almacenamiento y egreso se facturan de forma medible. Por ello, el importe real depende del consumo y debe confirmarse en la factura del espacio de trabajo (Railway, 2026b).")
    table(doc, ["Concepto", "Tipo", "Estimación"], [
        ("Railway Hobby", "OPEX", "USD 5/mes como mínimo; el excedente depende del uso."),
        ("Dominio propio", "OPEX opcional", "USD 15–25/año, según registrador y terminación."),
        ("Contingencia", "Reserva", "20% sobre el consumo mensual estimado."),
        ("Servidor físico", "CAPEX", "USD 0 en el modelo elegido."),
        ("Operación del demo", "OPEX presupuestado", "USD 10–25/mes para conservar margen; no equivale a una factura."),
    ], [2.0, 1.4, 2.9])
    body(doc, "En el proyecto académico se registró un esfuerzo planificado de 457.5 horas y una valorización hipotética de MXN 68,625. Esta cifra representa costo de trabajo académico y no un pago efectuado.")

    doc.add_heading("B. Plan de liberación", level=1)
    doc.add_heading("B.1 Estrategia de despliegue", level=2)
    body(doc, "Se emplea una liberación por reemplazo administrado de contenedor, equivalente a un rolling deployment de una sola réplica. Railway construye la imagen desde seguridad/Dockerfile, conserva la versión activa durante la construcción y sustituye el servicio al completar el despliegue. Debido a la única réplica, no se clasifica como blue-green ni como canary.")
    table(doc, ["Momento", "Actividad", "Responsable", "Comunicación"], [
        ("T−24 h", "Congelar cambios y ejecutar respaldo previo.", "Responsable técnico", "Aviso al equipo y al propietario."),
        ("T−60 min", "Confirmar variables, base en línea y plan de reversión.", "Desarrollo/DB", "Mensaje de inicio de ventana."),
        ("T0", "Ejecutar railway up y observar construcción.", "DevOps", "Estado en canal del proyecto."),
        ("T+10 min", "Ping, inicio de sesión y CRUD remoto.", "QA", "Resultado preliminar."),
        ("T+30 min", "Aceptar o revertir.", "Líder del proyecto", "Cierre de ventana e incidencias."),
    ], [1.0, 2.8, 1.25, 1.7])

    doc.add_heading("B.2 Lista de verificación de preproducción", level=2)
    table(doc, ["Verificación", "Evidencia", "Estado"], [
        ("Compilación de producción", "npx ng build --progress=false", "Aprobado"),
        ("Pruebas unitarias", "12 archivos; 13/13 pruebas", "Aprobado"),
        ("CRUD local de API", "test:api", "Aprobado"),
        ("Migración PostgreSQL", "Esquema idempotente; 15 tablas", "Aprobado"),
        ("Variables de entorno", "DATABASE_URL, DB_SSL, PORT", "Aprobado"),
        ("CRUD remoto", "test:remote; alta, cambio, consulta y baja", "Aprobado"),
        ("Prueba de carga", "No ejecutada", "Pendiente para producción"),
        ("Escaneo de seguridad", "Revisión básica; sin pentest", "Pendiente para producción"),
        ("Restauración de respaldo", "No ejecutada", "Pendiente para producción"),
        ("Pagos", "STRIPE_SECRET_KEY no configurada", "Fuera de alcance"),
    ], [2.3, 2.65, 1.45])
    figure(doc, EVIDENCE_DIR / "E06_validaciones.png", 2, "Resumen de validaciones ejecutadas", "Resultados producidos por los comandos del repositorio y el CLI de Railway. Las altas de prueba remota fueron eliminadas al finalizar.")

    doc.add_heading("B.3 Plan de contingencia y reversión", level=2)
    body(doc, "Se considera incidente de liberación cualquier error HTTP sostenido, imposibilidad de iniciar sesión, pérdida de conectividad con PostgreSQL o regresión en un flujo CRUD. Si ocurre, no se realizarán migraciones adicionales ni se eliminarán volúmenes.")
    for item in [
        "Detener la aceptación y conservar los registros del despliegue fallido.",
        "Redesplegar desde Railway el despliegue exitoso inmediatamente anterior o la etiqueta estable.",
        "Si el esquema cambió de manera destructiva, restaurar el respaldo previo en una base aislada y validar conteos antes de conmutar.",
        "Ejecutar /api/ping, inicio de sesión y la prueba CRUD remota.",
        "Comunicar el resultado, la pérdida máxima potencial de datos y la nueva ventana.",
    ]:
        bullet(doc, item)
    body(doc, "La reversión de la imagen no revierte automáticamente la base de datos. Los cambios de esquema deben ser compatibles hacia atrás o acompañarse de un respaldo verificado. El RTO y RPO declarados son objetivos de 60 minutos y 24 horas, respectivamente.")

    doc.add_heading("B.4 Resultado de la liberación", level=2)
    body(doc, "El despliegue 65659f6c-2dd3-4825-aaf7-e0d5cf82e9e9 finalizó con estado SUCCESS. Los servicios tiresis-web y Postgres quedaron en línea. La prueba remota posterior autenticó a la cuenta demo y validó guardias, reportes, entradas/salidas, edificios y cámaras. No quedaron registros de prueba intencionales, porque el script ejecutó limpieza al finalizar.")
    figure(doc, EVIDENCE_DIR / "E07_railway_success.png", 3, "Estado final del despliegue en Railway", "Representación de los datos consultados con Railway CLI. El enlace del panel requiere acceso autorizado a la cuenta del proyecto.")

    doc.add_heading("C. Inventario de artefactos y accesos", level=1)
    doc.add_heading("C.1 Repositorio, versión y enlaces", level=2)
    add_link_line(doc, "Repositorio", REPO_URL)
    add_link_line(doc, "Commit funcional", COMMIT_URL)
    add_link_line(doc, "Etiqueta de cierre", TAG_URL)
    add_link_line(doc, "Aplicación desplegada", APP_URL)
    add_link_line(doc, "Proyecto Railway", RAILWAY_PROJECT)
    add_link_line(doc, "Servicio de base de datos", RAILWAY_DB)
    add_link_line(doc, "Despliegue final", RAILWAY_DEPLOYMENT)
    body(doc, "Los enlaces de Railway requieren autenticación de la cuenta propietaria. La base de datos no tiene un enlace público de consulta: su DATABASE_URL permanece como variable privada dentro del proyecto. Esta separación evita publicar host, usuario y contraseña de PostgreSQL.")

    doc.add_heading("C.2 Credenciales de demostración", level=2)
    table(doc, ["Acceso", "Cuenta", "Contraseña / condición"], [
        ("Administrador TIRESIS", "admin@tiresis.demo", "cisco123"),
        ("Railway", "diegosolismg05@gmail.com", "Contraseña no almacenada; usar el acceso del propietario."),
        ("PostgreSQL", "Gestionado por Railway", "DATABASE_URL privada; no se incluye en el documento."),
    ], [1.7, 2.3, 2.4])
    body(doc, "Advertencia: la contraseña del administrador se entrega porque fue solicitada para la demostración. Debe cambiarse o eliminarse al concluir la evaluación. La versión actual guarda contraseñas sin hash y usa una autorización simplificada; no debe alojar información personal real.")

    doc.add_heading("C.3 Inventario de entregables", level=2)
    table(doc, ["Artefacto", "Ubicación", "Uso"], [
        ("Código web/API", "seguridad/", "Angular, Express y configuración de producción."),
        ("Imagen de despliegue", "seguridad/Dockerfile", "Compilación multietapa y ejecución en Railway."),
        ("Esquema SQL", "seguridad/database/schema.sql", "Creación idempotente, catálogos y relaciones."),
        ("Adaptador PostgreSQL", "seguridad/database/postgres.js", "Acceso a datos y compatibilidad con la API."),
        ("Migración", "seguridad/scripts/migrate-db.js", "Aplicación del esquema."),
        ("Validación de esquema", "seguridad/scripts/validate-schema.js", "Confirma tablas y reejecución segura."),
        ("Pruebas API", "seguridad/scripts/test-api.js", "CRUD local."),
        ("Pruebas remotas", "seguridad/scripts/test-remote-api.js", "CRUD contra Railway y limpieza."),
        ("Cambio de clave", "seguridad/scripts/set-admin-password.js", "Actualización controlada sin contraseña fija en código."),
        ("Manual técnico", "README.md y seguridad/README.md", "Instalación, configuración, pruebas y despliegue."),
        ("Documento de cierre", "Tiresis_cierre_proyecto.docx/.pdf", "Entrega formal y evidencias."),
        ("Evidencias", "documentacion/evidencias/", "Capturas y paneles técnicos reproducibles."),
    ], [1.75, 2.25, 2.4])

    doc.add_heading("C.4 Diccionario de datos resumido", level=2)
    table(doc, ["Tabla", "Propósito", "Relaciones o claves relevantes"], [
        ("sites", "Sitios administrados", "id UUID; code único."),
        ("admins", "Usuarios administradores", "email único; plan y rol."),
        ("site_memberships", "Asignación de usuarios a sitios", "site_id + user_id únicos."),
        ("guards", "Personal de guardia", "site_id; idEmpleado y document_id únicos por sitio."),
        ("report_types", "Catálogo de tipos", "id y code."),
        ("report_statuses", "Catálogo de estados", "id y code."),
        ("priorities", "Catálogo de prioridades", "id y code."),
        ("reports", "Incidentes reportados", "Sitio, guardia, tipo, estado y prioridad."),
        ("evidences", "Metadatos de evidencia", "Rutas, tipo y fecha."),
        ("report_evidences", "Unión reporte-evidencia", "Claves foráneas con cascada."),
        ("entries_exits", "Bitácora de accesos", "site_id, tipo, categoría y fecha."),
        ("buildings", "Polígonos/edificios", "site_id; id externo y geometría JSON."),
        ("cameras", "Cámaras y streams", "site_id; configuración JSON y estado."),
        ("notifications", "Avisos del sistema", "site_id; lectura, fecha y payload."),
        ("weekly_reports", "Informes semanales", "site_id; periodo y contenido JSON."),
    ], [1.5, 2.5, 2.4])

    doc.add_heading("C.5 Manual de construcción, despliegue y operación", level=2)
    body(doc, "Preparación local: instalar Node.js, ejecutar npm ci dentro de seguridad, copiar .env.example a .env y definir DATABASE_URL. La migración se ejecuta con npm run db:migrate y se comprueba con npm run db:validate. El servidor local se inicia con npm start. Para compilar el frontend se utiliza npx ng build --progress=false.")
    body(doc, "Despliegue: vincular el directorio seguridad al servicio web de Railway, crear PostgreSQL en el mismo proyecto, definir DATABASE_URL desde la referencia privada, DB_SSL=false y PORT=8080, y ejecutar railway up --service tiresis-web --detach. Al terminar se deben repetir las pruebas remotas con TEST_BASE_URL, TEST_ADMIN_EMAIL y TEST_ADMIN_PASSWORD.")
    body(doc, "Operación del administrador: abrir la aplicación, seleccionar Iniciar sesión y usar la cuenta demo. Desde el panel se consultan alertas, guardias, reportes, entradas y salidas, mapas, edificios y cámaras. Cada operación de demostración debe usar datos ficticios. Para finalizar, eliminar registros de prueba y cerrar sesión.")

    doc.add_heading("C.6 Evidencia de pruebas y UAT", level=2)
    table(doc, ["ID", "Caso", "Resultado", "Evidencia"], [
        ("U01", "Ping y disponibilidad HTTPS", "Aprobado", "E03"),
        ("U02", "Inicio de sesión con cisco123", "Aprobado", "test:remote"),
        ("U03", "Crear/modificar/eliminar guardia", "Aprobado", "test:api y test:remote"),
        ("U04", "Crear/atender/eliminar reporte", "Aprobado", "test:api y test:remote"),
        ("U05", "Registrar/modificar/eliminar entrada/salida", "Aprobado", "test:api y test:remote"),
        ("U06", "Crear/eliminar edificio", "Aprobado", "test:api y test:remote"),
        ("U07", "Crear/modificar/eliminar cámara", "Aprobado", "test:api y test:remote"),
        ("U08", "Aislamiento por administrador/sitio", "Parcial", "Encabezado y membresía validados; sin prueba multiusuario formal."),
        ("U09", "Carga y concurrencia", "Pendiente", "Requerido antes de producción."),
        ("U10", "Restauración y rollback de datos", "Pendiente", "Procedimiento documentado; ensayo no ejecutado."),
    ], [0.55, 2.85, 1.0, 2.0])

    doc.add_heading("D. Cierre formal del proyecto", level=1)
    doc.add_heading("D.1 Alcance planificado frente al entregado", level=2)
    table(doc, ["Componente", "Plan", "Entrega", "Evaluación"], [
        ("Web administrador", "Gestión integral", "Desplegada y validada con CRUD", "Cumplido para demo"),
        ("Base relacional", "Persistencia central", "PostgreSQL 18, 15 tablas", "Cumplido"),
        ("Aplicaciones móviles", "Cliente complementario", "Presentes en repositorio; no desplegadas en este cierre", "Fuera de aceptación"),
        ("Pagos", "Planes comerciales", "Interfaz heredada; Stripe no configurado", "Fuera de alcance"),
        ("Seguridad productiva", "Controles robustos", "Autenticación simplificada y contraseñas sin hash", "No cumplido; riesgo aceptado solo para demo"),
        ("Archivos persistentes", "Evidencias durables", "Sistema de archivos efímero", "Pendiente para producción"),
    ], [1.35, 1.65, 2.0, 1.4])

    doc.add_heading("D.2 Cronograma y presupuesto", level=2)
    body(doc, "El plan académico original contempló cinco bloques entre el 19 de octubre y el 23 de diciembre de 2026. La estabilización web, migración de base, despliegue y pruebas de cierre se concentraron el 30 de noviembre de 2026. No se dispone de bitácoras de horas reales confiables para comparar contra las 457.5 horas planificadas; por integridad, no se inventa una cifra ejecutada.")
    table(doc, ["Dimensión", "Planificada", "Real / comprobable", "Variación"], [
        ("Calendario", "19 oct.–23 dic. 2026", "Cierre técnico verificado: 30 nov. 2026", "Entrega funcional antes del fin planificado; actividades productivas quedan pendientes."),
        ("Esfuerzo", "457.5 h", "Sin registro consolidado", "No calculable."),
        ("Costo de trabajo", "MXN 68,625 hipotéticos", "Trabajo académico; sin comprobante de pago", "No calculable."),
        ("Infraestructura", "Nube de bajo costo", "Railway trial al cierre; Hobby sugerido", "OPEX desde USD 5/mes, sujeto a uso."),
    ], [1.25, 1.55, 2.15, 1.45])

    doc.add_heading("D.3 Lecciones aprendidas", level=2)
    for item in [
        "Una API que funciona localmente no garantiza que el navegador de producción use la URL correcta; las sustituciones de environment deben formar parte de la compilación verificada.",
        "Las migraciones idempotentes reducen el riesgo de reejecución y simplifican el arranque del contenedor.",
        "La aceptación debe comprobar flujos completos y limpieza de datos, no solo endpoints aislados.",
        "Separar aplicación, API y base de datos facilita diagnosticar problemas, aunque el demo empaquete web y API en un mismo contenedor.",
        "Un módulo visible no equivale a alcance aprobado; pagos, móvil y endurecimiento deben declararse expresamente como pendientes.",
        "Los respaldos solo son confiables después de probar una restauración; documentar RTO/RPO no sustituye el ensayo.",
        "El almacenamiento local de un contenedor no es apropiado para evidencias permanentes.",
        "Las credenciales demo facilitan la evaluación, pero deben revocarse y jamás reutilizarse en producción.",
    ]:
        bullet(doc, item)

    doc.add_heading("D.4 Riesgos residuales y trabajo posterior", level=2)
    table(doc, ["Riesgo", "Impacto", "Tratamiento requerido"], [
        ("Contraseñas sin hash", "Crítico", "Aplicar Argon2/bcrypt, sesiones firmadas, rotación y mínimos privilegios."),
        ("x-admin-id confiado", "Crítico", "Autorización del lado servidor con token y comprobación de rol/sitio."),
        ("Archivos efímeros", "Alto", "Objeto/volumen persistente, checksum, cuotas y retención."),
        ("Sin prueba de restauración", "Alto", "Automatizar pg_dump y ejecutar simulacro mensual."),
        ("Sin carga/pentest", "Alto", "Prueba concurrente, SAST/DAST y revisión OWASP antes de producción."),
        ("Una réplica", "Medio", "Salud, réplica adicional o estrategia blue-green según criticidad."),
        ("Dependencias CommonJS", "Bajo", "Revisar advertencias de optimización del build."),
    ], [2.1, 0.9, 3.4])

    doc.add_heading("D.5 Liberación de recursos y aceptación", level=2)
    body(doc, "Se liberan las instancias y procesos locales usados para pruebas. Permanecen como recursos operativos el proyecto Railway, PostgreSQL y el repositorio GitHub. La cuenta propietaria debe conservar acceso, revisar facturación y respaldos, rotar las credenciales demo y decidir si mantiene los servicios después de la evaluación.")
    body(doc, "Criterio de aceptación: la entrega se considera aceptada como demostración académica cuando el enlace público responde, la cuenta demo inicia sesión, los flujos CRUD descritos pasan y el repositorio contiene código, esquema, manuales, evidencias y etiqueta final. Esta aceptación no certifica seguridad ni disponibilidad productiva.")
    table(doc, ["Rol / nombre", "Firma", "Fecha"], [
        ("Responsable del proyecto", "____________________________", "____ / ____ / 2026"),
        ("Responsable técnico", "____________________________", "____ / ____ / 2026"),
        ("Representante / docente", "____________________________", "____ / ____ / 2026"),
    ], [2.3, 2.4, 1.6])

    doc.add_heading("Referencias", level=1)
    references = [
        ("Angular. (2026). Angular version compatibility. https://angular.dev/reference/versions", "https://angular.dev/reference/versions"),
        ("PostgreSQL Global Development Group. (2026). Backup and restore. https://www.postgresql.org/docs/current/backup.html", "https://www.postgresql.org/docs/current/backup.html"),
        ("Railway. (2026a). Volume backups. https://docs.railway.com/volumes/backups", "https://docs.railway.com/volumes/backups"),
        ("Railway. (2026b). Pricing. https://railway.com/pricing", "https://railway.com/pricing"),
        ("Railway. (2026c). Deployments reference. https://docs.railway.com/deployments/reference", "https://docs.railway.com/deployments/reference"),
        ("Railway. (2026d). Understanding your bill. https://docs.railway.com/pricing/understanding-your-bill", "https://docs.railway.com/pricing/understanding-your-bill"),
    ]
    for text, url in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        p.paragraph_format.line_spacing = 2
        p.add_run(text.split("https://")[0])
        add_hyperlink(p, "https://" + text.split("https://", 1)[1], url)

    doc.add_heading("Anexo A. Evidencias visuales", level=1)
    visual_evidence = [
        (EVIDENCE_DIR / "E01_sitio_publico.png", 4, "Aplicación TIRESIS disponible públicamente", f"Captura automatizada de {APP_URL} el 30 de noviembre de 2026."),
        (EVIDENCE_DIR / "E03_api_ping.png", 5, "Respuesta del endpoint de salud", "El estado ok y la marca de tiempo confirman una respuesta de la API desplegada."),
        (EVIDENCE_DIR / "E04_repositorio_github.png", 6, "Repositorio con el commit funcional publicado", f"La captura muestra el commit {COMMIT_SHA[:7]} en la rama main."),
    ]
    for path, number, title, note in visual_evidence:
        if path.exists():
            figure(doc, path, number, title, note)

    doc.add_heading("Anexo B. Matriz de trazabilidad", level=1)
    table(doc, ["Requisito de la tarea", "Sección", "Evidencia"], [
        ("Modelo y diagrama de infraestructura", "A.1–A.2", "Figura 1"),
        ("Hardware, software, ancho de banda y continuidad", "A.2–A.4", "Tablas de especificación y DRP"),
        ("Costos CAPEX/OPEX", "A.5", "Presupuesto y referencias Railway"),
        ("Estrategia, comunicación y checklist", "B.1–B.2", "Figura 2 y matriz de estado"),
        ("Contingencia, RTO y RPO", "B.3", "Procedimiento de reversión"),
        ("Repositorio, versión y manual", "C.1–C.5", "Commit, etiqueta y rutas"),
        ("Base, migraciones y diccionario", "C.3–C.4", "schema.sql y 15 tablas"),
        ("Pruebas y UAT", "C.6", "U01–U10"),
        ("Alcance, calendario, presupuesto y lecciones", "D.1–D.3", "Comparativos de cierre"),
        ("Aceptación y firmas", "D.5", "Acta de aceptación"),
    ], [2.5, 1.2, 2.7])

    doc.add_heading("Anexo C. Registro de verificación", level=1)
    body(doc, "Comandos reproducibles ejecutados para el cierre:")
    for command in [
        "npx ng build --progress=false",
        "npx ng test --watch=false --reporters=dot",
        "npm run test:api",
        "npm run db:validate",
        "railway up --service tiresis-web --detach",
        "npm run test:remote",
        "git push origin main",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(command)
        run.font.name = "Courier New"
        run.font.size = Pt(10)
    body(doc, "Resultado consolidado: build aprobado; 13/13 pruebas unitarias; CRUD local y remoto aprobado; 15 tablas; despliegue SUCCESS; commit funcional publicado. El presente documento y su PDF se incorporan en un commit de documentación posterior y la etiqueta de cierre apunta al conjunto completo.")

    # Actualizar campos al abrir en Word y conservar vínculos.
    settings = doc.settings._element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)
    doc.save(DOCX_PATH)
    print(DOCX_PATH)


if __name__ == "__main__":
    create_architecture()
    create_validation_panel()
    create_railway_panel()
    build_document()
