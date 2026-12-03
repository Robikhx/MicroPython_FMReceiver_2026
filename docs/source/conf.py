
import os
import sys
import re
import shutil

project = 'Micropico FM Receiver with Digital Tuning'
copyright = '2026, Robert Tarnita, Daniel Marchis, Comsa Danut'
author = 'Robert Tarnita, Daniel Marchis, Comsa Danut'

# Paths
source_dir = os.path.dirname(os.path.abspath(__file__))
repo_root = os.path.abspath(os.path.join(source_dir, '../..'))

html_static_path = ['_static']

sys.path.insert(0, os.path.join(repo_root, 'src'))

# Extensions
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.autosummary',
    'sphinx.ext.napoleon',
    'sphinx.ext.viewcode',
    'myst_parser',
    'sphinx_copybutton',
    'sphinx_rtd_theme',
]

# HTML theme
html_theme = 'sphinx_rtd_theme'

html_theme_options = {
    'collapse_navigation': False,
    'sticky_navigation': True,
    'navigation_depth': 4,
    'includehidden': True,
    'titlesonly': False,
}

autosummary_generate = True

# Markdown support
myst_enable_extensions = [
    "colon_fence",
    "dollarmath",
    "html_image",
    "tables",
]

# Mock MicroPython-specific modules
autodoc_mock_imports = [
    "machine",
    "micropython",
    "utime",
    "ujson",
]

# --------------------------------------------------
# README synchronization and automatic section split
# --------------------------------------------------

readme_path = os.path.join(repo_root, 'README.md')
readme_copy = os.path.join(source_dir, 'readme.md')

# Synchronize the latest repository README
shutil.copyfile(readme_path, readme_copy)

with open(readme_copy, encoding='utf-8') as f:
    lines = f.readlines()

# Find numbered level-two headings (## 1. Section)
section_starts = [
    i for i, line in enumerate(lines)
    if re.match(r'^##\s+\d+\.\s+', line)
]

# Remove previously generated files
for filename in os.listdir(source_dir):
    if (
        filename.startswith('readme_section_')
        and filename.endswith('.md')
    ):
        os.remove(os.path.join(source_dir, filename))

# Keep the README introduction
intro = lines[:section_starts[0]] if section_starts else lines

# Remove the original README H1 to avoid duplicate page titles
if intro and intro[0].startswith('# '):
    intro = intro[1:]

with open(
    os.path.join(source_dir, 'readme_intro.md'),
    'w',
    encoding='utf-8'
) as f:
    f.writelines(intro)

toctree_entries = []

# Generate one Markdown file per numbered section
for number, start in enumerate(section_starts):

    end = (
        section_starts[number + 1]
        if number + 1 < len(section_starts)
        else len(lines)
    )

    section = lines[start:end]

    heading = re.sub(r'^##\s+', '', section[0]).strip()

    slug = re.sub(
        r'[^\w]+',
        '_',
        heading.lower()
    ).strip('_')

    filename = f'readme_section_{number + 1:02d}_{slug}.md'

    # Promote section heading to page title
    section[0] = '# ' + heading + '\n'

    # Promote nested headings by one level
    for i in range(1, len(section)):
        match = re.match(r'^(#{3,})\s+', section[i])

        if match:
            section[i] = (
                '#' * (len(match.group(1)) - 1)
                + section[i][len(match.group(1)):]
            )

    with open(
        os.path.join(source_dir, filename),
        'w',
        encoding='utf-8'
    ) as f:
        f.writelines(section)

    toctree_entries.append('   ' + filename[:-3])

# Generate navigation automatically
with open(
    os.path.join(source_dir, 'readme_sections.rst'),
    'w',
    encoding='utf-8'
) as f:

    f.write('README Sections\n')
    f.write('===============\n\n')
    f.write('.. toctree::\n')
    f.write('   :maxdepth: 3\n\n')

    f.write('\n'.join(toctree_entries))
    f.write('\n')

# Exclude the unsplit README copy
exclude_patterns = ['readme.md']


# --------------------------------------------------
# Copy image assets after HTML generation
# --------------------------------------------------

def copy_html_assets(app, exception):
    if exception is None and app.builder.format == 'html':

        for asset_dir in ['images', 'design']:

            src = os.path.join(repo_root, asset_dir)
            dst = os.path.join(app.outdir, asset_dir)

            if os.path.exists(src):
                shutil.copytree(
                    src,
                    dst,
                    dirs_exist_ok=True
                )


def setup(app):
    app.connect('build-finished', copy_html_assets)
