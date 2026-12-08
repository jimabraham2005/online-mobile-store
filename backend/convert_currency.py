import glob
import re

files = glob.glob('templates/**/*.html', recursive=True)
for f in files:
    with open(f, 'r', encoding='utf-8') as fp:
        content = fp.read()

    # Replace $ with ₹ in HTML templates
    content = content.replace('>$', '>₹')
    content = content.replace('($)', '(₹)')
    content = content.replace('($', '(₹')
    content = content.replace('over $500', 'over ₹10,000')
    content = content.replace('over ₹500', 'over ₹10,000')
    content = content.replace('> $500', '> ₹10,000')
    content = content.replace('> ₹500', '> ₹10,000')
    content = content.replace('500|add', '10000|add')
    
    # Regex: replace '$' immediately before {{ or digits
    content = re.sub(r'\$(\{\{)', r'₹\1', content)
    content = re.sub(r'\$(\d+)', r'₹\1', content)
    content = content.replace(' $', ' ₹')
    content = content.replace('\"$', '\"₹')

    with open(f, 'w', encoding='utf-8') as fp:
        fp.write(content)

print(f"Processed {len(files)} template files.")
