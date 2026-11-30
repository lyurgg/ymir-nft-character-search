"""Build a standalone item-code dictionary from the captured verified mappings."""
import csv
import io
import json
import re
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from item_mappings import load_item_mappings

ROOT = Path(__file__).parent


def known_wallet_nfts(characters=None):
    """Index observed ownership, without assigning ownership at a trade's date."""
    if characters is None:
        from generate_html import load_characters, CSV_PATH
        characters = load_characters(CSV_PATH)
    wallets = {}
    def address(value):
        value = str(value or '').lower()
        return value if re.fullmatch(r'0x[0-9a-f]{40}', value) and value != '0x'+'0'*40 else None
    for character in characters:
        nft = int(character['nft_id'])
        market = character.get('market') or {}
        current = address(market.get('owner'))
        observed = {address(row.get('wallet')) for row in character.get('owner_history', [])}
        for transfer in character.get('transfers', []):
            observed.update(address(transfer.get(side)) for side in ('from', 'to'))
        observed.add(current)
        for wallet in observed - {None}:
            wallets.setdefault(wallet, {})[nft] = {
                'id': nft, 'name': character.get('character_name') or 'Unnamed character',
                'current': wallet == current, 'checked_at': market.get('checked_at') if wallet == current else None,
            }
    return {wallet: sorted(rows.values(), key=lambda row: (not row['current'], row['id']))
            for wallet, rows in sorted(wallets.items())}


def wallet_nft_replacements(characters=None):
    return {
        '__KNOWN_WALLET_NFTS__': json.dumps(known_wallet_nfts(characters), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'),
        '__WALLET_NFT_SCRIPT__': (ROOT / 'wallet-nfts.js').read_text(encoding='utf-8'),
    }


def load_items():
    data = load_item_mappings()
    if data.get('schema_version') != 1 or not isinstance(data.get('items'), dict):
        raise ValueError('Unsupported item-code lookup schema')
    rows = []
    for code, item in data['items'].items():
        if not re.fullmatch(r'[0-9]{1,20}', code):
            raise ValueError('Invalid item code in lookup')
        if item.get('verification') != 'verified_base_item_name':
            continue
        name = item.get('name')
        if not isinstance(name, str) or not name.strip():
            raise ValueError('Verified item is missing its English name')
        rows.append((code, name))
    return data, sorted(rows, key=lambda row: (row[1].casefold(), int(row[0])))


def items_csv():
    _, rows = load_items()
    stream = io.StringIO(newline='')
    writer = csv.writer(stream)
    writer.writerow(('item_code', 'english_name'))
    for code, name in rows:
        # Preserve literal names when this file is opened in a spreadsheet.
        safe_name = "'"+name if name.startswith(('=', '+', '-', '@', '\t', '\r')) else name
        writer.writerow((code, safe_name))
    return stream.getvalue()


def generate_items():
    data, rows = load_items()
    checked = datetime.fromisoformat(data['checked_at'].replace('Z', '+00:00'))
    checked = checked.astimezone(timezone(timedelta(hours=8))).strftime('%b %d, %Y · %H:%M PHT')
    html_rows = ''.join(
        f'<tr data-code="{code}" data-name="{escape(name, quote=True)}">'
        f'<td><a class="item-code" href="items.html?q={code}" aria-label="Link to item {code}">{code}</a></td>'
        f'<td><strong>{escape(name)}</strong></td><td><a href="item-sales.html?code={code}">Find purchases →</a></td></tr>'
        for code, name in rows[:50])
    replacements = {
        '__THEME_CSS__': (ROOT / 'theme.css').read_text(encoding='utf-8'),
        '__ITEMS_CSS__': (ROOT / 'items.css').read_text(encoding='utf-8'),
        '__ITEMS_SCRIPT__': (ROOT / 'items.js').read_text(encoding='utf-8'),
        '__ITEM_ROWS__': html_rows,
        '__ITEM_COUNT__': str(len(rows)),
        '__ITEM_CHECKED__': escape(checked),
        '__ITEM_BUILD__': escape(data['client_content_build']),
        '__ITEM_DATA__': json.dumps(rows, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'),
    }
    html = (ROOT / 'items-template.html').read_text(encoding='utf-8')
    for token, value in replacements.items():
        html = html.replace(token, value)
    return html


def generate_item_sales(characters=None):
    _, rows = load_items()
    html = (ROOT / 'item-sales-template.html').read_text(encoding='utf-8')
    replacements = {
        '__THEME_CSS__': (ROOT / 'theme.css').read_text(encoding='utf-8'),
        '__SALES_CSS__': (ROOT / 'item-sales.css').read_text(encoding='utf-8'),
        '__SALES_CORE__': (ROOT / 'item-sales-core.js').read_text(encoding='utf-8'),
        '__SALES_SCRIPT__': (ROOT / 'item-sales.js').read_text(encoding='utf-8'),
        '__SALE_NAMES__': json.dumps(dict(rows), ensure_ascii=False).replace('<', '\\u003c'),
        **wallet_nft_replacements(characters),
    }
    for token, value in replacements.items():
        html = html.replace(token, value)
    return html
