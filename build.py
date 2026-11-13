# Generates bilingual (English/Spanish) website concepts for Rhode Island small businesses.
# Adapted from the Bay Area law-office concept generator (Oct 30, 2026).
# Facts come only from each business's public Google Maps listing and its own Facebook or
# Nextdoor page, checked Nov 5, 2026. Likely home addresses are shown as the town only.
# Run: python3 build.py
import html, os, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))

ICONS = {
    'tax': '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M12 6h18l8 8v28H12zM30 6v8h8M18 22h14M18 29h14M18 36h8"/></svg>',
    'roof': '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M4 24 24 8l20 16M10 20v20h28V20M20 40V28h8v12"/></svg>',
    'floor': '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 10h36v28H6zM6 19h36M6 28h36M18 10v9M30 19v9M14 28v10M34 28v10"/></svg>',
    'paint': '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M8 8h28v10H8zM36 13h4v10H22v6M19 29h6v12h-6z"/></svg>',
    'leaf': '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M10 38C10 18 22 8 40 8c0 18-10 30-30 30zM10 38l16-16"/></svg>',
}

# key -> (English title, English description, Spanish title, Spanish description)
SERVICES = {
    'tax_personal': ('Personal tax returns', 'Individual and family tax preparation, filed on time.', 'Impuestos personales', 'Preparación de impuestos individuales y familiares, a tiempo.'),
    'tax_business': ('Business taxes', 'Tax preparation for small businesses and the self-employed.', 'Impuestos de negocios', 'Preparación de impuestos para pequeños negocios y trabajadores independientes.'),
    'quickbooks': ('QuickBooks setup &amp; training', 'Get your books set up right and your staff trained to use them.', 'QuickBooks y capacitación', 'Configuración de su contabilidad y capacitación para su personal.'),
    'payroll': ('Payroll processing', 'Payroll handled so your team is paid correctly and on time.', 'Nómina', 'Procesamos su nómina para que su equipo cobre correctamente y a tiempo.'),
    'roofing': ('Roofing', 'Roof replacement and repairs for Rhode Island homes.', 'Techos', 'Reemplazo y reparación de techos para casas en Rhode Island.'),
    'exterior': ('Exterior renovations', 'Siding and exterior work that protects and refreshes your home.', 'Renovaciones exteriores', 'Revestimiento y trabajos exteriores que protegen y renuevan su casa.'),
    'home_improvement': ('Home improvement', 'One call for repairs, upgrades and renovation projects.', 'Mejoras del hogar', 'Una sola llamada para reparaciones, mejoras y renovaciones.'),
    'remodel': ('Kitchen &amp; bath remodeling', 'Kitchens and bathrooms rebuilt to fit how you live.', 'Remodelación de cocinas y baños', 'Cocinas y baños renovados a su gusto.'),
    'siding': ('Vinyl siding', 'A face lift for your home with durable vinyl siding.', 'Revestimiento de vinilo', 'Una nueva cara para su casa con revestimiento de vinilo duradero.'),
    'hardwood_refinish': ('Hardwood refinishing', 'Sanding and refinishing that brings old floors back to life.', 'Restauración de madera', 'Lijado y acabado que devuelven la vida a sus pisos.'),
    'hardwood_install': ('Hardwood installation', 'New hardwood floors installed cleanly and on schedule.', 'Instalación de madera', 'Pisos de madera nuevos, instalados con cuidado y a tiempo.'),
    'flooring': ('Carpet &amp; flooring', 'Carpet, vinyl and other flooring for every room.', 'Alfombras y pisos', 'Alfombras, vinil y otros pisos para cada cuarto.'),
    'paint_interior': ('Interior painting', 'Clean lines and careful prep, room by room.', 'Pintura interior', 'Líneas limpias y buena preparación, cuarto por cuarto.'),
    'paint_exterior': ('Exterior painting', 'Exterior paint that protects your home and looks sharp.', 'Pintura exterior', 'Pintura exterior que protege su casa y se ve muy bien.'),
    'pressure_wash': ('Pressure washing', 'Siding, decks and walkways cleaned before painting or on their own.', 'Lavado a presión', 'Limpieza de paredes, terrazas y caminos.'),
    'cabinets': ('Cabinet painting', 'A new look for your kitchen without replacing the cabinets.', 'Pintura de gabinetes', 'Una cocina con nueva cara sin cambiar los gabinetes.'),
    'handyman': ('Handyman services', 'The small repairs and odd jobs on your list.', 'Servicios de mantenimiento', 'Las reparaciones pequeñas que tiene pendientes.'),
    'lawn': ('Lawn care', 'Regular mowing and lawn care for homes and businesses.', 'Cuidado del césped', 'Corte y cuidado del césped para casas y negocios.'),
    'landscape_design': ('Landscape design &amp; installation', 'Plantings and yard layouts designed and installed.', 'Diseño de jardines', 'Diseño e instalación de jardines y plantas.'),
    'hardscape': ('Hardscapes &amp; patios', 'Patios, walkways and retaining walls built to last.', 'Patios y muros', 'Patios, caminos y muros de contención duraderos.'),
    'masonry': ('Masonry', 'Stone and masonry work for walls, steps and walkways.', 'Albañilería', 'Trabajos de piedra para muros, escalones y caminos.'),
}

HEROES = {
    'tax': ('Taxes done right.<br>Done <em>locally.</em>', 'Impuestos bien hechos.<br>Aquí <em>mismo.</em>'),
    'roof': ('Roofs built<br>to <em>last.</em>', 'Techos hechos<br>para <em>durar.</em>'),
    'build': ('Home projects.<br>Done <em>right.</em>', 'Proyectos del hogar.<br>Bien <em>hechos.</em>'),
    'floor': ('Floors you’ll<br><em>love.</em>', 'Pisos que le van a<br><em>encantar.</em>'),
    'paint': ('A fresh coat.<br>A clean <em>finish.</em>', 'Pintura nueva.<br>Acabado <em>impecable.</em>'),
    'leaf': ('Yards that look<br><em>cared for.</em>', 'Jardines que se ven<br><em>cuidados.</em>'),
}

# kind: 'office' (tax/accounting) or 'trade'. town=None shows "Rhode Island" only.
BIZ = [
    dict(slug='computerized-financials', name='Computerized Financials', brand='COMPUTERIZED', small='FINANCIALS · WESTERLY', icon='tax', hero='tax', accent='#7fb3d5', kind='office',
         town='Westerly', phone='(401) 596-9179', address='101 Franklin St, Unit 1C, Westerly, RI', services=['tax_personal', 'tax_business', 'quickbooks', 'payroll'],
         facts=[('Tax · QuickBooks · Payroll', 'Services'), ('Westerly', 'Rhode Island')], noun=('an accounting and tax office', 'una oficina de contabilidad e impuestos')),
    dict(slug='westerly-tax-group', name='Westerly Tax Group', brand='WESTERLY TAX', small='GROUP · MAIN STREET', icon='tax', hero='tax', accent='#c9a45c', kind='office',
         town='Westerly', phone='(401) 596-1060', address='137 Main St, Westerly, RI', services=['tax_personal', 'tax_business'],
         facts=[('Tax preparation', 'Services'), ('137 Main St', 'Westerly, RI')], noun=('a tax preparation office', 'una oficina de preparación de impuestos')),
    dict(slug='project-r', name='Project R Exterior Renovations', brand='PROJECT R', small='EXTERIOR RENOVATIONS', icon='roof', hero='roof', accent='#e05a4f', kind='trade',
         town='Middletown', phone='(401) 662-8059', address=None, services=['roofing', 'exterior', 'home_improvement'],
         facts=[('Roofing · Exteriors', 'Services'), ('Middletown', 'Rhode Island')], noun=('a roofing and exterior renovation company', 'una empresa de techos y renovaciones exteriores')),
    dict(slug='hd-construction', name='HD Construction', brand='HD CONSTRUCTION', small='HOME IMPROVEMENT', icon='roof', hero='build', accent='#e8b04b', kind='trade',
         town=None, phone='(401) 347-4409', address=None, services=['home_improvement', 'remodel', 'exterior'],
         facts=[('One-stop shop', 'Home improvement'), ('Rhode Island', 'Local company')], noun=('a home improvement company', 'una empresa de mejoras del hogar')),
    dict(slug='floodys', name='Floody’s Hardwood Flooring', brand='FLOODY’S', small='HARDWOOD FLOORING', icon='floor', hero='floor', accent='#d79a7a', kind='trade',
         town=None, phone='(401) 944-8090', address=None, services=['hardwood_refinish', 'hardwood_install'],
         facts=[('Recommended', 'by neighbors on Nextdoor'), ('Refinishing · Installs', 'Hardwood floors')], noun=('a hardwood flooring company', 'una empresa de pisos de madera')),
    dict(slug='les-floor-service', name='Le’s Floor Service', brand='LE’S FLOOR', small='SERVICE · CRANSTON', icon='floor', hero='floor', accent='#a5c48a', kind='trade',
         town='Cranston', phone='(401) 272-8677', address=None, services=['hardwood_refinish', 'hardwood_install'],
         facts=[('Recommended', 'by neighbors on Nextdoor'), ('Cranston', 'Rhode Island')], noun=('a hardwood floor company', 'una empresa de pisos de madera')),
    dict(slug='aml-construction', name='AML Construction', brand='AML', small='CONSTRUCTION · NEWPORT', icon='floor', hero='build', accent='#6fa8dc', kind='trade',
         town='Newport', phone='(401) 864-7884', address=None, services=['hardwood_install', 'home_improvement'],
         facts=[('100% recommend', '16 Facebook reviews'), ('Locally owned', 'Newport, RI')], noun=('a locally owned home improvement company', 'una empresa local de mejoras del hogar')),
    dict(slug='ocean-state-floors', name='Ocean State Floors', brand='OCEAN STATE', small='FLOORS · WARWICK', icon='floor', hero='floor', accent='#6fb3ff', kind='trade',
         town='Warwick', phone='(401) 641-7314', address=None, services=['flooring', 'hardwood_install'],
         facts=[('Carpet &amp; flooring', 'For every room'), ('Warwick', 'Rhode Island')], noun=('a carpet and flooring company', 'una empresa de alfombras y pisos')),
    dict(slug='ferraro', name='Ferraro Home Products', brand='FERRARO', small='HOME PRODUCTS · WESTERLY', icon='roof', hero='build', accent='#c9a45c', kind='trade',
         town='Westerly', phone='(401) 596-5092', address='27 Railroad Ave, Westerly, RI', services=['remodel', 'siding', 'home_improvement'],
         facts=[('60+ years', 'in business'), ('Westerly', 'Rhode Island')], noun=('a home improvement contractor with over 60 years in business', 'un contratista de mejoras del hogar con más de 60 años'),
         since=('Over 60 years in business', 'Más de 60 años en el negocio')),
    dict(slug='js-custom-painting', name='JS Custom Painting', brand='JS CUSTOM', small='PAINTING', icon='paint', hero='paint', accent='#e05a4f', kind='trade',
         town='Woonsocket', phone='(401) 442-0547', address=None, services=['paint_interior', 'paint_exterior', 'pressure_wash'],
         facts=[('25+ years', 'painting experience'), ('Woonsocket', 'Rhode Island')], noun=('a painting and pressure washing company', 'una empresa de pintura y lavado a presión'),
         since=('25+ years of experience', 'Más de 25 años de experiencia')),
    dict(slug='fine-finish', name='Fine Finish Painting RI', brand='FINE FINISH', small='PAINTING RI', icon='paint', hero='paint', accent='#d98bd0', kind='trade',
         town=None, phone='(401) 265-9028', address=None, services=['cabinets', 'paint_interior', 'paint_exterior'],
         facts=[('Fully insured', 'Painting company'), ('Cabinets', 'Interior · Exterior')], noun=('a fully insured painting company', 'una empresa de pintura asegurada')),
    dict(slug='touch-of-class', name='Touch of Class Painting &amp; Handyman Service', brand='TOUCH OF CLASS', small='PAINTING &amp; HANDYMAN', icon='paint', hero='paint', accent='#e8b04b', kind='trade',
         town=None, phone='(401) 771-9012', address=None, services=['paint_interior', 'paint_exterior', 'handyman'],
         facts=[('96% recommend', '38 Facebook reviews'), ('Providence area', 'Pawtucket · Cranston · East Providence')], noun=('a painting and handyman service', 'un servicio de pintura y mantenimiento')),
    dict(slug='martins-landscaping', name='Martins Landscaping', brand='MARTINS', small='LANDSCAPING', icon='leaf', hero='leaf', accent='#8fb8a8', kind='trade',
         town='Warwick', phone='(401) 525-6408', address=None, services=['lawn', 'masonry'],
         facts=[('100% recommend', '22 Facebook reviews'), ('Homes · Businesses', 'Residential &amp; commercial')], noun=('a lawn care and landscaping company', 'una empresa de jardinería')),
    dict(slug='murdock-landscaping', name='Murdock Landscaping', brand='MURDOCK', small='LANDSCAPING · WESTERLY', icon='leaf', hero='leaf', accent='#a5c48a', kind='trade',
         town='Westerly', phone='(401) 474-3855', address='170 Post Rd, Westerly, RI', services=['landscape_design', 'lawn', 'hardscape'],
         facts=[('Design · Lawn · Hardscapes', 'Services'), ('Westerly', 'Rhode Island')], noun=('a landscaping and lawn maintenance contractor', 'un contratista de jardinería y mantenimiento')),
]

CSS = ('html[lang=es] .en,html[lang=en] .es{display:none!important}'
       '.lang-btn{border:1px solid var(--line);background:none;color:#fff;padding:11px 14px;font-size:12px;font-weight:700;cursor:pointer}'
       '.panel{height:490px;background:linear-gradient(160deg,#16263c,#0b1422);border:1px solid var(--line);border-radius:3px;padding:44px;display:flex;flex-direction:column;justify-content:center;gap:26px}'
       '.panel .big{font:700 64px/1 "Barlow Condensed",sans-serif;text-transform:uppercase;color:var(--accent)}'
       '.panel dl{margin:0;display:grid;gap:16px}.panel dt{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:#8ea0b5}.panel dd{margin:2px 0 0;font-size:15px;font-weight:600}'
       '.story-panel{height:440px;background:var(--accent);color:var(--ink);display:flex;align-items:flex-end;padding:40px;font:700 54px/1 "Barlow Condensed",sans-serif;text-transform:uppercase}'
       '@media(max-width:800px){.panel{height:auto;padding:32px}.panel .big{font-size:48px}.story-panel{height:300px;font-size:44px}.lang-btn{padding:9px 10px;font-size:11px}}')


def page(b):
    e = html.escape

    def t(en, es):
        return f'<span class="en" lang="en">{en}</span><span class="es" lang="es">{es}</span>'

    tel = '+1' + ''.join(c for c in b['phone'] if c.isdigit())
    plain = html.unescape(b['name'])
    town = b['town']
    where_en = b['address'] or (f'{town}, Rhode Island' if town else 'Rhode Island')
    place = f'{town}, Rhode Island' if town else 'Rhode Island'
    mapq = urllib.parse.quote_plus(b['address'] or f'{plain}, {town or ""} RI')
    maps = f'https://www.google.com/maps/search/?api=1&query={mapq}'
    svcs = [SERVICES[k] for k in b['services']]
    svc_names = t(' · '.join(s[0] for s in svcs[:3]), ' · '.join(s[2] for s in svcs[:3]))
    office = b['kind'] == 'office'
    cta = t('Call the office', 'Llame a la oficina') if office else t('Request an estimate', 'Pida un presupuesto')
    cta_short = t('CALL THE OFFICE ↗', 'LLAME A LA OFICINA ↗') if office else t('CALL FOR AN ESTIMATE ↗', 'LLAME PARA UN PRESUPUESTO ↗')
    h1 = t(*HEROES[b['hero']])
    n_en, n_es = b['noun']
    lead = t(f'{plain} is {n_en} in {place}. {"Call to schedule an appointment." if office else "Call to talk about your project and get an estimate."}',
             f'{plain} es {n_es} en {place}. {"Llame para hacer una cita." if office else "Llame para hablar de su proyecto y pedir un presupuesto."}')
    big = (town or 'Rhode Island').upper().replace(' ', '<br>', 1)
    panel = [(t('Services', 'Servicios'), svc_names), (t('Area', 'Zona'), where_en), (t('Phone', 'Teléfono'), b['phone'])]
    panel_html = ''.join(f'<div><dt>{a}</dt><dd>{v}</dd></div>' for a, v in panel)
    marks = ['✓', '★', '⌖']
    trust_items = list(b['facts'])
    trust_items.insert(1, (t('English &amp; Spanish', 'Inglés y español'), t('Website in both languages', 'Sitio web en dos idiomas')))
    trust = ''.join(f'<div><span class="mark" aria-hidden="true">{marks[i % 3]}</span><div><b>{a}</b><small>{c}</small></div></div>' for i, (a, c) in enumerate(trust_items[:3]))
    word_en, word_es = ('SERVICE', 'SERVICIO')
    svc_html = ''.join(f'<article class="service"><div class="num">0{i+1} / {t(word_en, word_es)}</div><span class="arrow" aria-hidden="true">↗</span><h3>{t(a, c)}</h3><p>{t(d1, d2)}</p></article>' for i, (a, d1, c, d2) in enumerate(svcs[:3]))
    nav_items = [('services', 'Services', 'Servicios'), ('about', 'About', 'Nosotros'), ('contact', 'Contact', 'Contacto')]
    nav = ''.join(f'<a href="#{h}">{t(a, c)}</a>' for h, a, c in nav_items)
    since = b.get('since')
    about_extra = t(f' {since[0]}.', f' {since[1]}.') if since else ''
    steps = ([('Call the office', 'Tell us what you need help with.', 'Llame a la oficina', 'Cuéntenos en qué le podemos ayudar.'),
              ('Bring your documents', 'W-2s, 1099s, receipts and last year’s return.', 'Traiga sus documentos', 'W-2, 1099, recibos y la declaración del año pasado.'),
              ('File with confidence', 'Know where you stand before you sign.', 'Declare con confianza', 'Sepa cómo queda antes de firmar.')] if office else
             [('Give us a call', 'Tell us about the job and your timeline.', 'Llámenos', 'Cuéntenos del trabajo y sus tiempos.'),
              ('Get an estimate', 'We look at the job and give you a clear price.', 'Reciba un presupuesto', 'Revisamos el trabajo y le damos un precio claro.'),
              ('We get it done', 'Quality work, cleaned up when we leave.', 'Hacemos el trabajo', 'Trabajo de calidad y todo limpio al terminar.')])
    steps_html = ''.join(f'<div class="step"><b>0{i+1}</b><div><strong>{t(a, c)}</strong><span>{t(d1, d2)}</span></div></div>' for i, (a, d1, c, d2) in enumerate(steps))
    faq = ([('How do I get started?', 'Call the office to schedule a time.', '¿Cómo empiezo?', 'Llame a la oficina para hacer una cita.'),
            ('Do you work with small businesses?', 'Call to ask about business returns, bookkeeping and payroll.', '¿Trabajan con negocios?', 'Llame para preguntar por impuestos de negocios, contabilidad y nómina.')] if office else
           [('How do I get an estimate?', 'Call and describe the job. We will set up a time to look at it.', '¿Cómo pido un presupuesto?', 'Llame y describa el trabajo. Haremos una cita para verlo.'),
            ('What areas do you serve?', f'We work in and around {place}. Call to check your town.', '¿Dónde trabajan?', f'Trabajamos en {place} y alrededores. Llame para confirmar su ciudad.')])
    faq.append(('Is this the official website?', 'No. This is an independent design concept prepared by Aansh Bali. Content needs the business’s approval before any official launch.',
                '¿Es este el sitio oficial?', 'No. Es un concepto de diseño independiente preparado por Aansh Bali. El contenido necesita la aprobación del negocio antes de publicarse.'))
    faq_html = ''.join(f'<details><summary>{t(a, c)}</summary><p>{t(d1, d2)}</p></details>' for a, d1, c, d2 in faq)
    subj = urllib.parse.quote(f'Zoom walkthrough - {plain} website concept')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="description" content="Unofficial website concept for {b['name']} in {place}, prepared by independent developer Aansh Bali."><title>{b['name']} | Website Concept by Aansh Bali</title><link rel="icon" href="../assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="../assets/style.css"><style>:root{{--accent:{b['accent']}}}{CSS}</style></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="preview">{t("UNOFFICIAL WEBSITE CONCEPT · AANSH BALI", "CONCEPTO DE SITIO WEB NO OFICIAL · AANSH BALI")} <button type="button" data-proposal>{t("View proposal ↗", "Ver propuesta ↗")}</button></div>
<header class="nav"><div class="wrap nav-inner"><a href="#" aria-label="{b['name']}"><span class="brand">{ICONS[b['icon']]}<span>{b['brand']}<small>{b['small']}</small></span></span></a><nav class="nav-links" id="main-menu" aria-label="Main navigation">{nav}</nav><button class="lang-btn" type="button" data-lang-toggle>Español</button><a class="nav-phone" href="tel:{tel}" aria-label="Call {b['name']} at {b['phone']}"><span aria-hidden="true">↗</span>{b['phone']}</a><button class="menu-toggle" type="button" aria-controls="main-menu" aria-expanded="false">Menu</button></div></header>
<main id="main"><section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><div class="eyebrow">{place} · {svc_names}</div><h1>{h1}</h1><p>{lead}</p><div class="actions"><a class="btn btn-primary" href="tel:{tel}">{cta} <span aria-hidden="true">↗</span></a><a class="btn btn-outline" href="#services">{t("Our services", "Servicios")} <span aria-hidden="true">↓</span></a></div><div class="hero-note"><span class="dot"></span>{t("Call to confirm hours.", "Llame para confirmar el horario.")}</div></div><div class="hero-photo"><div class="panel"><div class="big">{big}</div><dl>{panel_html}</dl></div><a class="photo-label" href="tel:{tel}"><span><small>{cta_short}</small><strong>{b['phone']}</strong></span><span class="round-arrow" aria-hidden="true">↗</span></a></div></div></section>
<div class="trust"><div class="wrap trust-inner">{trust}</div></div>
<section class="block light" id="services"><div class="wrap"><div class="heading"><div><div class="eyebrow">{t("What we do", "Lo que hacemos")}</div><h2>{t("Done right.<br>The first time.", "Bien hecho.<br>Desde la primera vez.")}</h2></div><p>{t("Every job is different. Call to talk it through.", "Cada trabajo es diferente. Llame y lo platicamos.")}</p></div><div class="service-grid">{svc_html}</div></div></section>
<section class="block" id="about"><div class="wrap story-grid"><div class="story-image"><div class="story-panel">{t("Local.<br>Reliable.", "Local.<br>Confiable.")}</div></div><div class="story-copy"><div class="eyebrow">{t("About us", "Nosotros")}</div><h2>{t("Start with<br>a <em>call.</em>", "Empiece con<br>una <em>llamada.</em>")}</h2><p>{t(f"{plain} is {n_en} serving {place}.", f"{plain} es {n_es} en {place}.")}{about_extra}</p><div class="steps">{steps_html}</div></div></div></section>
<section class="block light" id="contact"><div class="wrap contact-grid"><div class="contact-copy"><div class="eyebrow">{t("Contact", "Contacto")}</div><h2>{t("Let’s talk<br>about it.", "Hablemos<br>de su proyecto.")}</h2><p>{t("Call during business hours.", "Llame en horario de oficina.")}</p><div class="contact-items"><div><small>{t("Phone", "Teléfono")}</small><strong><a href="tel:{tel}">{b['phone']}</a></strong></div><div><small>{t("Area", "Zona")}</small><strong>{where_en}</strong></div><div><small>{t("Hours", "Horario")}</small><strong>{t("Call to confirm", "Llame para confirmar")}</strong></div></div><a class="btn btn-primary" href="tel:{tel}">{cta} <span aria-hidden="true">↗</span></a></div><div class="contact-map"><iframe title="Map: {b['name']}" src="https://www.google.com/maps?q={mapq}&amp;z=13&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe><div class="map-bottom"><span>{place}</span><a href="{e(maps)}" target="_blank" rel="noopener noreferrer">Google Maps ↗</a></div></div></div></section>
<section class="block"><div class="wrap faq-grid"><div><div class="eyebrow">{t("Before you call", "Antes de llamar")}</div><h2>{t("Common<br>questions.", "Preguntas<br>frecuentes.")}</h2></div><div>{faq_html}</div></div></section>
<section class="callout"><div class="wrap"><div><h2>{t("Ready to<br>get started?", "¿Listo para<br>empezar?")}</h2><p>{t("Call today.", "Llame hoy.")}</p></div><a class="btn btn-paper" href="tel:{tel}">{b['phone']} <span aria-hidden="true">↗</span></a></div></section></main>
<footer class="footer"><div class="wrap"><div class="footer-top"><a href="#"><span class="brand">{ICONS[b['icon']]}<span>{b['brand']}<small>{b['small']}</small></span></span></a><nav class="footer-nav" aria-label="Footer navigation">{nav}</nav></div><div class="footer-bottom"><p>Unofficial website concept. Not commissioned or endorsed by {b['name']}. Details come from the business’s public Google Maps, Facebook or Nextdoor listing and require its confirmation before launch.</p><div>Website by <a href="https://aanshbali.com/" target="_blank" rel="noopener noreferrer">Aansh Bali ↗</a><br><a href="../credits.html">Information sources</a></div></div></div></footer>
<a class="mobile-call" href="tel:{tel}"><span>{cta_short}</span><strong>{b['phone']}</strong></a>
<dialog id="proposal" aria-labelledby="proposal-title"><button class="dialog-close" type="button" data-close aria-label="Close proposal">×</button><div class="eyebrow">A website proposal from Aansh Bali</div><h2 id="proposal-title">Here’s what this<br>could become.</h2><p>I’m an independent web developer in Fremont, CA. You work directly with me from the first idea through launch, and we can finalize everything together on a quick call or Zoom.</p><div class="price">$400 <small>flat website build</small></div><ul><li>A finished mobile-friendly website in English, Spanish or both</li><li>Your services, photos and contact details</li><li>Tap-to-call buttons, Google Maps link and basic search setup</li><li>Your own content and final approval before launch</li></ul><p><strong>$15/year for your domain name. No monthly fees.</strong></p><div class="actions"><a class="btn btn-primary" href="mailto:aanshsbali@gmail.com?subject={subj}">Book a Zoom walkthrough ↗</a><a class="btn btn-outline" href="https://aanshbali.com/" target="_blank" rel="noopener noreferrer">My work ↗</a></div><p class="proposal-fine">This is a sample, not an agreed project or an official website. Final scope, including the languages, is agreed before work begins.</p></dialog>
<script src="../assets/site.js" defer></script><script src="../assets/lang.js" defer></script></body></html>
'''


def hub():
    cards = ''.join(f'<a class="hub-card" href="./{b["slug"]}/"><div><small>{(b["town"] or "RHODE ISLAND").upper()}</small><h2>{b["name"]}</h2><span>Explore the concept ↗</span></div></a>' for b in BIZ)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>Rhode Island Website Concepts — Aansh Bali</title><link rel="icon" href="./assets/favicon.svg"><link rel="stylesheet" href="./assets/style.css"><style>:root{{--accent:#7fb3d5}}.hub-card{{grid-template-columns:1fr}}.hub-card>div{{padding:32px}}</style></head><body><main class="hub"><div class="wrap"><div class="eyebrow">Independent website concepts · Aansh Bali</div><h1>Rhode Island<br><em style="color:var(--accent);font-style:normal">concepts.</em></h1><p>Unofficial sample websites for Rhode Island small businesses, prepared for review.</p><div class="hub-grid">{cards}</div><p style="font-size:12px">These are unofficial concepts for review. <a href="https://aanshbali.com/" style="text-decoration:underline">View my work ↗</a> · <a href="./credits.html" style="text-decoration:underline">Information sources</a></p></div></main></body></html>
'''


def credits():
    items = ''.join(f'<li><strong>{b["name"]}</strong> — public Google Maps listing and the business’s own Facebook or Nextdoor page</li>' for b in BIZ)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Concept sources — Aansh Bali</title><link rel="stylesheet" href="./assets/style.css"></head><body><main class="wrap" style="padding:60px 0;max-width:850px"><div class="eyebrow">Concept review information</div><h1 style="font-size:65px;margin:20px 0">Sources.</h1><p>These concepts were prepared independently by Aansh Bali from public information. They contain no photographs from the businesses. Content requires each business’s review and approval before any official launch.</p><ul style="line-height:2.1;margin:30px 0">{items}</ul><p>Phone numbers, towns, services and review counts were recorded November 5, 2026; the K&K and Realistic Painting contacts were checked November 13, 2026. Likely home addresses are shown as the town only. Hours and services require confirmation. These concepts are excluded from indexing via robots directives, which are not access controls.</p><p style="margin-top:30px"><a href="./" style="text-decoration:underline">← All concepts</a> · <a href="https://aanshbali.com/" style="text-decoration:underline">Aansh’s work ↗</a></p></main></body></html>
'''


# New contacts verified from their own public business pages on November 13, 2026.
import json
SERVICES.update({
    'vinyl_install': ('Vinyl flooring installation', 'Vinyl flooring installed for your project.', 'Instalación de pisos de vinilo', 'Instalación de pisos de vinilo para su proyecto.'),
    'paint_residential': ('Residential painting', 'Painting services for homes in the area.', 'Pintura residencial', 'Servicios de pintura para casas de la zona.'),
    'paint_light_commercial': ('Light commercial painting', 'Painting for local offices and small commercial spaces.', 'Pintura comercial ligera', 'Pintura para oficinas y pequeños espacios comerciales.')
})
with open(os.path.join(ROOT, 'new-businesses-2026-11-13.json')) as new_file:
    BIZ.extend(json.load(new_file))

for b in BIZ:
    os.makedirs(os.path.join(ROOT, b['slug']), exist_ok=True)
    with open(os.path.join(ROOT, b['slug'], 'index.html'), 'w') as fh:
        fh.write(page(b))
    print('wrote', b['slug'])
with open(os.path.join(ROOT, 'index.html'), 'w') as fh:
    fh.write(hub())
with open(os.path.join(ROOT, 'credits.html'), 'w') as fh:
    fh.write(credits())
