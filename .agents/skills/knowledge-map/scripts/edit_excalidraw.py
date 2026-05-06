"""
edit_excalidraw.py - Edit Obsidian Excalidraw (.excalidraw.md) files

Handles the lz-string compressed JSON format used by the Obsidian Excalidraw plugin.
Supports: decompress, modify element properties, add elements, recompress.

Usage:
  python edit_excalidraw.py <command> <file> [options]

Commands:
  decompress <file>                    - Print decompressed JSON to stdout
  get-elements <file>                  - List all elements with id, type, text
  modify <file> --id <id> --set <json> - Modify element properties
  modify-by-text <file> --text <str> --set <json> - Modify element by text content
  add <file> --elements <json>         - Add new elements (JSON array)
  create <file> --template <type>      - Create new file from template

Examples:
  python edit_excalidraw.py decompress overview.excalidraw.md
  python edit_excalidraw.py modify file.excalidraw.md --id "abc123" --set '{"backgroundColor":"#b2f2bb"}'
  python edit_excalidraw.py modify-by-text file.excalidraw.md --text "5.1" --set '{"backgroundColor":"#b2f2bb"}'
  python edit_excalidraw.py add file.excalidraw.md --elements '[{"id":"new1","type":"rectangle",...}]'
"""

import argparse
import json
import re
import sys
import lzstring


def read_excalidraw_md(filepath):
    """Read an .excalidraw.md file and return (frontmatter, text_elements, compressed_json, footer)."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split into sections
    # Frontmatter: from start to first "---" block end
    # Text Elements: from "# Excalidraw Data" to "%%"
    # Drawing: compressed-json block
    # Footer: after "%%"

    # Extract frontmatter
    fm_match = re.match(r'^(---\n.*?\n---\n)', content, re.DOTALL)
    frontmatter = fm_match.group(1) if fm_match else ''

    # Extract text elements section
    te_match = re.search(r'(# Excalidraw Data\n.*?)(?=%%)', content, re.DOTALL)
    text_elements = te_match.group(1) if te_match else '# Excalidraw Data\n\n## Text Elements\n'

    # Extract compressed-json
    cj_match = re.search(r'```compressed-json\s*\n(.*?)\n```', content, re.DOTALL)
    if not cj_match:
        raise ValueError("No compressed-json block found in file")

    b64_data = re.sub(r'\s+', '', cj_match.group(1))

    # Extract footer (everything after the closing ```)
    footer_match = re.search(r'```\s*\n(%%.*?)$', content, re.DOTALL)
    footer = footer_match.group(1) if footer_match else '%%\n'

    # Decompress
    x = lzstring.LZString()
    decompressed = x.decompressFromBase64(b64_data)
    if not decompressed:
        raise ValueError("Failed to decompress lz-string data")

    data = json.loads(decompressed)
    return frontmatter, text_elements, data, footer


def write_excalidraw_md(filepath, frontmatter, text_elements, data, footer):
    """Write back an .excalidraw.md file with recompressed JSON."""
    x = lzstring.LZString()
    json_str = json.dumps(data, ensure_ascii=False, indent='\t')
    compressed = x.compressToBase64(json_str)

    # Format compressed data in chunks (match Obsidian's formatting)
    # The plugin writes it as a single line, but we'll format nicely
    content = f'{frontmatter}{text_elements}\n%%\n## Drawing\n```compressed-json\n{compressed}\n```\n{footer}'

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)


def cmd_decompress(args):
    """Print decompressed JSON to stdout."""
    _, _, data, _ = read_excalidraw_md(args.file)
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_get_elements(args):
    """List all elements."""
    _, _, data, _ = read_excalidraw_md(args.file)
    for elem in data.get('elements', []):
        elem_type = elem.get('type', '?')
        elem_id = elem.get('id', '?')
        text = ''
        if elem_type == 'text':
            text = elem.get('text', '')[:60].replace('\n', '\\n')
        elif elem_type in ('rectangle', 'ellipse', 'diamond'):
            # Check for bound text
            pass
        bg = elem.get('backgroundColor', '')
        link = elem.get('link', '')
        link_str = f' link={link}' if link else ''
        print(f'{elem_id:20s} {elem_type:12s} bg={bg:10s}{link_str} {text}')


def cmd_modify(args):
    """Modify element by ID."""
    frontmatter, text_elements, data, footer = read_excalidraw_md(args.file)

    props = json.loads(args.set_elem)
    found = False
    for elem in data.get('elements', []):
        if elem.get('id') == args.id:
            elem.update(props)
            found = True
            break

    if not found:
        print(f"Element with id '{args.id}' not found", file=sys.stderr)
        sys.exit(1)

    write_excalidraw_md(args.file, frontmatter, text_elements, data, footer)
    print(f"Modified element '{args.id}'")


def cmd_modify_by_text(args):
    """Modify element by text content (partial match)."""
    frontmatter, text_elements, data, footer = read_excalidraw_md(args.file)

    props = json.loads(args.set_elem)
    found_count = 0
    for elem in data.get('elements', []):
        if elem.get('type') == 'text' and args.text in elem.get('text', ''):
            # Also modify the parent container if it has a containerId
            container_id = elem.get('containerId')
            if container_id:
                for container in data.get('elements', []):
                    if container.get('id') == container_id:
                        container.update(props)
                        found_count += 1
            # Also modify the text element itself for non-container properties
            for key, value in props.items():
                if key not in ('width', 'height'):  # Skip size props for text
                    elem[key] = value
            found_count += 1

    if found_count == 0:
        print(f"No element with text containing '{args.text}' found", file=sys.stderr)
        sys.exit(1)

    write_excalidraw_md(args.file, frontmatter, text_elements, data, footer)
    print(f"Modified {found_count} element(s) matching text '{args.text}'")


def cmd_add(args):
    """Add new elements to the diagram."""
    frontmatter, text_elements, data, footer = read_excalidraw_md(args.file)

    new_elements = json.loads(args.elements)
    if not isinstance(new_elements, list):
        new_elements = [new_elements]

    data.setdefault('elements', []).extend(new_elements)

    # Update text elements section if new elements contain text
    text_lines = []
    for elem in new_elements:
        if elem.get('type') == 'text' and 'text' in elem:
            elem_id = elem.get('id', '')
            text = elem['text']
            text_lines.append(f'{text} ^{elem_id}')

    if text_lines:
        # Insert before the %% marker
        text_elements = text_elements.rstrip('\n') + '\n'
        for line in text_lines:
            text_elements += f'{line}\n'
        text_elements += '\n'

    write_excalidraw_md(args.file, frontmatter, text_elements, data, footer)
    print(f"Added {len(new_elements)} element(s)")


def cmd_create(args):
    """Create a new .excalidraw.md file from a template."""
    template = args.template

    if template == 'chapter':
        data = {
            "type": "excalidraw",
            "version": 2,
            "source": "https://github.com/zsviczian/obsidian-excalidraw-plugin/releases/tag/2.22.3",
            "elements": [],
            "appState": {
                "theme": "light",
                "viewBackgroundColor": "#ffffff",
                "currentItemStrokeColor": "#1e1e1e",
                "currentItemBackgroundColor": "transparent",
                "currentItemFillStyle": "solid",
                "currentItemStrokeWidth": 2,
                "currentItemStrokeStyle": "solid",
                "currentItemRoughness": 1,
                "currentItemOpacity": 100,
                "currentItemFontFamily": 5,
                "currentItemFontSize": 20,
                "currentItemTextAlign": "left",
                "currentItemStartArrowhead": None,
                "currentItemEndArrowhead": "arrow",
            },
            "files": {}
        }
    else:
        print(f"Unknown template: {template}", file=sys.stderr)
        sys.exit(1)

    frontmatter = '---\n\nexcalidraw-plugin: parsed\ntags: [excalidraw]\n\n---\n'
    header = '==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠==\n\n'
    text_elements = f'# Excalidraw Data\n\n## Text Elements\n\n'
    footer = '%%\n'

    write_excalidraw_md(args.file, frontmatter, text_elements, data, footer)
    print(f"Created new file: {args.file}")


def main():
    parser = argparse.ArgumentParser(description='Edit Obsidian Excalidraw files')
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # decompress
    p_decompress = subparsers.add_parser('decompress', help='Print decompressed JSON')
    p_decompress.add_argument('file', help='Path to .excalidraw.md file')

    # get-elements
    p_get = subparsers.add_parser('get-elements', help='List all elements')
    p_get.add_argument('file', help='Path to .excalidraw.md file')

    # modify
    p_modify = subparsers.add_parser('modify', help='Modify element by ID')
    p_modify.add_argument('file', help='Path to .excalidraw.md file')
    p_modify.add_argument('--id', required=True, help='Element ID to modify')
    p_modify.add_argument('--set', dest='set_elem', required=True, help='JSON properties to set')

    # modify-by-text
    p_mbt = subparsers.add_parser('modify-by-text', help='Modify element by text content')
    p_mbt.add_argument('file', help='Path to .excalidraw.md file')
    p_mbt.add_argument('--text', required=True, help='Text to search for (partial match)')
    p_mbt.add_argument('--set', dest='set_elem', required=True, help='JSON properties to set')

    # add
    p_add = subparsers.add_parser('add', help='Add new elements')
    p_add.add_argument('file', help='Path to .excalidraw.md file')
    p_add.add_argument('--elements', required=True, help='JSON array of elements to add')

    # create
    p_create = subparsers.add_parser('create', help='Create new file from template')
    p_create.add_argument('file', help='Path for new .excalidraw.md file')
    p_create.add_argument('--template', required=True, choices=['chapter'], help='Template type')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        'decompress': cmd_decompress,
        'get-elements': cmd_get_elements,
        'modify': cmd_modify,
        'modify-by-text': cmd_modify_by_text,
        'add': cmd_add,
        'create': cmd_create,
    }

    commands[args.command](args)


if __name__ == '__main__':
    main()
