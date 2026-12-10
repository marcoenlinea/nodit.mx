"""Convierte las páginas .dc.html del lienzo en un sitio estático de vista previa."""
import re, os, shutil, json

SRC = '/home/claude/nodit/src/'
OUT = '/home/claude/nodit/site/'

PAGES = [  # archivo origen, archivo destino, nombre corto para etiquetas
    ('Main', 'index.html', 'Inicio'),
    ('Servicios', 'servicios.html', 'Servicios'),
    ('Contacto', 'contacto.html', 'Contacto'),
    ('Deportistas', 'deportistas.html', 'Deportistas'),
    ('Artistas', 'artistas.html', 'Artistas'),
    ('PyMEs', 'pymes.html', 'PyMEs'),
    ('Resico', 'personas-fisicas-resico.html', 'RESICO'),
    ('Svc-Maquila', 'maquila-contable.html', 'Maquila contable'),
    ('Svc-Fiscal', 'consultoria-fiscal.html', 'Consultoría fiscal'),
    ('Svc-Financiera', 'consultoria-financiera.html', 'Consultoría financiera'),
    ('Svc-Administrativo', 'apoyo-administrativo.html', 'Apoyo administrativo'),
    ('Svc-Sistemas', 'sistemas-administrativos.html', 'Sistemas administrativos'),
    ('Nosotros', 'nosotros.html', 'Nosotros'),
    ('FAQ', 'preguntas-frecuentes.html', 'Preguntas frecuentes'),
    ('Recursos', 'recursos.html', 'Recursos'),
    ('Articulo', 'articulo-declaracion-anual.html', 'Artículo'),
    ('Privacidad', 'aviso-de-privacidad.html', 'Aviso de privacidad'),
    ('Gracias', 'gracias.html', 'Gracias'),
    ('Error404', '404.html', 'Error 404'),
]
FILEMAP = {src + '.dc.html': dst for src, dst, _ in PAGES}

# Enlaces del pie (anclas del lienzo) -> páginas reales, por texto
FOOTER_TEXT = {
    'Maquila contable': 'maquila-contable.html', 'Consultoría fiscal': 'consultoria-fiscal.html',
    'Consultoría financiera': 'consultoria-financiera.html', 'Apoyo administrativo': 'apoyo-administrativo.html',
    'Sistemas administrativos': 'sistemas-administrativos.html', 'PyMEs': 'pymes.html',
    'Personas físicas y RESICO': 'personas-fisicas-resico.html', 'Deportistas': 'deportistas.html',
    'Artistas': 'artistas.html', 'Nosotros': 'nosotros.html', 'Preguntas frecuentes': 'preguntas-frecuentes.html',
    'Asesoría inicial': 'contacto.html', 'Términos y condiciones': 'aviso-de-privacidad.html',
}

def read(n):
    return open(SRC + n + '.dc.html', encoding='utf-8').read()

# encabezado común: el de Deportistas ya enlaza páginas
dep = read('Deportistas')
HEADER = dep[dep.index('<header '):dep.index('</header>') + len('</header>')]

def convert_templates(html):
    # sc-if (de adentro hacia afuera)
    pat = re.compile(r'<sc-if value="\{\{(\w+)\}\}"[^>]*>((?:(?!<sc-if ).)*?)</sc-if>', re.S)
    while True:
        new = pat.sub(lambda m: '<div class="if" data-if="%s">%s</div>' % (m.group(1), m.group(2)), html)
        if new == html:
            break
        html = new
    assert '<sc-' not in html, 'quedó una plantilla sin convertir'
    html = re.sub(r'onClick="\{\{(\w+)\}\}"', r'data-act="\1"', html)
    html = html.replace('aria-expanded="{{menuAria}}"', 'aria-expanded="false"')
    assert '{{' not in html, re.findall(r'.{40}\{\{.{30}', html)[:3]
    return html

def fix_links(html):
    for src, dst in FILEMAP.items():
        html = html.replace('href="%s' % src, 'href="%s' % dst)
    html = html.replace('/_blob/b631c8be5dd56a83fd395331c964a1c3', 'img/nodit-logo.png')
    html = html.replace('/_blob/8460f91fd88667e0790f3dacef5aba91', 'img/nodit-logo-blanco.png')
    html = html.replace('href="#aviso"', 'href="aviso-de-privacidad.html"')
    return html

def fix_footer(footer):
    def rep(m):
        href, inner = m.group(1), m.group(2)
        text = re.sub(r'<[^>]+>', '', inner).strip()
        if href.startswith('#') and text in FOOTER_TEXT:
            return m.group(0).replace('href="%s"' % href, 'href="%s"' % FOOTER_TEXT[text], 1)
        return m.group(0)
    return re.sub(r'<a href="([^"]*)"[^>]*>(.*?)</a>', rep, footer, flags=re.S)

HEAD_EXTRA = '''<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="img/nodit-logo.png">
<link rel="stylesheet" href="preview.css">
<script src="site.js" defer></script>
'''

def build(src, dst, label):
    s = read(src)
    title = re.search(r'<title>(.*?)</title>', s).group(1)
    helmet = s[s.index('<helmet>') + len('<helmet>'):s.index('</helmet>')]
    after = s[s.index('</helmet>') + len('</helmet>'):s.index('</x-dc>')]
    # contenido: reemplazar encabezado por el común
    h0, h1 = after.index('<header '), after.index('</header>') + len('</header>')
    after = after[:h0] + HEADER + after[h1:]
    f0, f1 = after.index('<footer '), after.index('</footer>') + len('</footer>')
    after = after[:f0] + fix_footer(after[f0:f1]) + after[f1:]
    # el formulario envía a la página de gracias en vista previa
    body = fix_links(convert_templates(after))
    perfil = re.search(r"perfil: '(\w+)'", s)
    perfil = perfil.group(1) if perfil else 'empresa'
    html = ('<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>%s</title>\n<meta name="claude:search" content="Vista previa navegable del sitio web de Nodit, despacho contable y fiscal: inicio, servicios, páginas por tipo de cliente, contacto y formulario. Sitio de marketing en azul con círculos tipo ábaco y etiquetas de sección para revisión.">\n%s%s</head>\n'
            '<body data-page="%s" data-perfil="%s">\n%s\n</body>\n</html>\n') % (title, HEAD_EXTRA, helmet, label, perfil, body)
    open(OUT + dst, 'w', encoding='utf-8').write(html)

for src, dst, label in PAGES:
    build(src, dst, label)

shutil.copy('/home/claude/nodit/tools/site.js', OUT + 'site.js')
shutil.copy('/home/claude/nodit/tools/preview.css', OUT + 'preview.css')
open(OUT + 'robots.txt', 'w').write('User-agent: *\nDisallow: /\n')
open(OUT + '_headers', 'w').write('/*\n  X-Robots-Tag: noindex, nofollow\n')
print('ok', len(PAGES))
