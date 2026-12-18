"""Bounded design tokens and sanitized inline formatting, shared by editor/export."""
import html
import re
from urllib.parse import urlsplit
from bs4 import BeautifulSoup, NavigableString, Tag
from django.core.exceptions import ValidationError

PAGE_DEFAULTS = {'theme':'dark','font':'site','width':910,'text_size':17,'heading_size':42,'line_height':1.8,'gap':22,'section_lines':True}
BLOCK_DEFAULTS = {'font':'inherit','size':0,'weight':'inherit','align':'left','gap':-1,'top':0,'color':'','image_width':100,'height':32,'line':'thin'}
FONTS = {'site':'Jost, Arial, sans-serif','system':'system-ui, sans-serif','serif':'Georgia, serif','arial':'Arial, sans-serif','inherit':'inherit'}
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')

def enum(v, values, name):
    if not isinstance(v,str) or v not in values: raise ValidationError(f'Invalid {name}.')
    return v

def number(v, low, high, name, integer=True):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not low<=v<=high or (integer and not isinstance(v,int)):
        raise ValidationError(f'{name} must be between {low} and {high}.')
    return v

def page_design(raw=None):
    if not isinstance(raw if raw is not None else {},dict): raise ValidationError('Invalid page appearance.')
    d={**PAGE_DEFAULTS,**(raw or {})}
    if not isinstance(d['section_lines'],bool): raise ValidationError('Invalid section separators.')
    return {'theme':enum(d['theme'],('dark','light'),'theme'),'font':enum(d['font'],('site','system','serif','arial'),'font'),
        'width':number(d['width'],560,1200,'Content width'),'text_size':number(d['text_size'],12,28,'Text size'),
        'heading_size':number(d['heading_size'],24,64,'Heading size'),'line_height':number(d['line_height'],1.2,2.4,'Line height',False),
        'gap':number(d['gap'],0,100,'Block gap'),'section_lines':d['section_lines']}

def block_design(raw=None):
    if not isinstance(raw if raw is not None else {},dict): raise ValidationError('Invalid block appearance.')
    d={**BLOCK_DEFAULTS,**(raw or {})}
    color=d['color']
    if not isinstance(color,str) or (color and not HEX.fullmatch(color)): raise ValidationError('Choose a valid six-digit color.')
    if d['size']!=0: number(d['size'],12,72,'Block font size')
    elif type(d['size']) is not int: raise ValidationError('Invalid block font size.')
    return {'font':enum(d['font'],FONTS,'block font'),'size':d['size'],'weight':enum(d['weight'],('inherit','400','500','600','700'),'font weight'),
        'align':enum(d['align'],('left','center','right','justify'),'alignment'),'gap':number(d['gap'],-1,120,'Block bottom space'),
        'top':number(d['top'],0,120,'Block top space'),'color':color,'image_width':number(d['image_width'],25,100,'Image width'),
        'height':number(d['height'],8,180,'Spacer height'),'line':enum(d['line'],('thin','accent','double'),'separator')}

def page_css(d):
    d=page_design(d)
    return f"--doc-font:{FONTS[d['font']]};--doc-width:{d['width']}px;--doc-text:{d['text_size']}px;--doc-heading:{d['heading_size']}px;--doc-leading:{d['line_height']};--doc-gap:{d['gap']}px"

def block_css(d):
    d=block_design(d)
    styles=[f"--block-align:{d['align']}",f"--block-top:{d['top']}px",f"--image-width:{d['image_width']}%",f"--spacer-height:{d['height']}px"]
    if d['font']!='inherit': styles.append(f"--block-font:{FONTS[d['font']]}")
    if d['weight']!='inherit': styles.append(f"--block-weight:{d['weight']}")
    if d['gap']>=0: styles.append(f"--block-gap:{d['gap']}px")
    if d['size']: styles.append(f"--block-size:{d['size']}px")
    if d['color']: styles.append(f"--block-color:{d['color']}")
    return ';'.join(styles)

def safe_href(value):
    if not isinstance(value,str) or len(value)>600 or any(c.isspace() for c in value): return ''
    try: u=urlsplit(value)
    except ValueError: return ''
    if u.scheme=='https' and u.hostname and not u.username and not u.password: return value
    if re.fullmatch(r'[a-z0-9][a-z0-9_-]*\.html(?:#[a-zA-Z0-9_-]+)?',value): return 'https://www.wallnfloor.com/'+value
    if re.fullmatch(r'#[a-zA-Z0-9_-]+',value): return value
    return ''

def sanitize_inline(value):
    """No arbitrary attributes, images, styles, scripts or unsafe links."""
    if not isinstance(value,str) or len(value)>80000: raise ValidationError('Formatted content is too long.')
    doc=BeautifulSoup(value,'html.parser')
    aliases={'b':'strong','i':'em','strike':'s'}
    allowed={'strong','em','u','s','a','br','code'}
    banned={'script','style','iframe','object','embed','svg','math','form','template','noscript'}
    def walk(node,depth=0):
        if depth>60: raise ValidationError('Formatted content is nested too deeply.')
        if isinstance(node,NavigableString):
            if type(node) is not NavigableString: return ''
            return html.escape(str(node),quote=False)
        if not isinstance(node,Tag): return ''
        name=aliases.get(node.name,node.name)
        if name in banned: return ''
        if name=='br': return '<br>'
        inside=''.join(walk(c,depth+1) for c in node.children)
        if name=='a':
            href=safe_href(node.get('href',''))
            return f'<a href="{html.escape(href,quote=True)}">{inside}</a>' if href else inside
        if name in allowed: return f'<{name}>{inside}</{name}>'
        if name in ('div','p','li'): return inside+'<br>'
        return inside
    return ''.join(walk(c) for c in doc.children) if doc else ''

def plain_from_inline(value):
    soup=BeautifulSoup(value,'html.parser')
    for br in soup.find_all('br'): br.replace_with('\n')
    return soup.get_text()
