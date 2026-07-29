#!/usr/bin/env python3
"""
csv_to_wallet_xml.py

Convert a password CSV export to either KDE Wallet XML or Falkon browser XML
for import.

Usage:
    # Falkon format (default)
    python3 csv_to_wallet_xml.py input.csv --format falkon > falkon_passwords.xml

    # KWallet format
    python3 csv_to_wallet_xml.py input.csv --format kwallet > kwallet_import.xml
    python3 csv_to_wallet_xml.py input.csv --format kwallet --folder "Web Passwords" > kwallet_import.xml

Falkon import:
    1. In Falkon, go to Preferences → Password Manager
    2. Click "Import" and select the generated XML file

KWallet import:
    1. Open KWallet Manager (kwalletmanager5), unlock your wallet
    2. File → Import XML → Select the generated file
    3. Verify entries appear under the folder(s)

Security note: Both XML files contain passwords in PLAIN TEXT.
Delete them after import:  shred -u output.xml
"""

import argparse
import csv
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import quote, urlparse
from xml.dom import minidom


def sanitize_for_xml(text):
    """Remove control characters illegal in XML 1.0."""
    if text is None:
        return ""
    return "".join(
        ch for ch in text
        if ch == "\t" or ch == "\n" or ch == "\r"
        or (0x20 <= ord(ch) <= 0xD7FF)
        or (0xE000 <= ord(ch) <= 0xFFFD)
    )


def extract_server(url, title):
    """Extract server/domain from URL or title."""
    url = (url or "").strip()
    title = (title or "").strip()

    if url:
        # Ensure URL has a scheme for urlparse
        if "://" not in url:
            url = "https://" + url
        parsed = urlparse(url)
        if parsed.netloc:
            return parsed.netloc

    # Fallback: extract from title like "server.com (user@email.com)"
    if title:
        m = re.match(r"^([^(\s]+)", title)
        if m:
            return m.group(1).strip()
        # Or just use the first word
        parts = title.split()
        if parts:
            return parts[0]

    return ""


def build_falkon_data(username, password):
    """
    Build the Falkon <data> field: URL-encoded form data.
    Example: username=bear&amp;password=dmcATi.b.m%3Cc3xp!
    """
    # Percent-encode values (safe='' means encode everything except alphanumerics + _.-
    enc_user = quote(username, safe="")
    enc_pass = quote(password, safe="")
    return f"username={enc_user}&password={enc_pass}"


def csv_to_falkon_xml(csv_path):
    """Convert CSV to Falkon passwords.xml format."""
    root = ET.Element("passwords", version="1.0")

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = sanitize_for_xml(row.get("Title", "").strip())
            url = sanitize_for_xml(row.get("URL", "").strip())
            username = sanitize_for_xml(row.get("Username", "").strip())
            password = sanitize_for_xml(row.get("Password", "").strip())

            server = extract_server(url, title)
            if not server:
                continue

            entry = ET.SubElement(root, "entry")
            ET.SubElement(entry, "server").text = server
            ET.SubElement(entry, "username").text = username
            ET.SubElement(entry, "password").text = password
            ET.SubElement(entry, "data").text = build_falkon_data(username, password)

    return _prettify_xml(root)


def csv_to_kwallet_xml(csv_path, folder_name="Imported Passwords", password_folder="Passwords"):
    """Convert CSV to KDE Wallet XML format."""
    wallet = ET.Element("wallet")
    main_folder = ET.SubElement(wallet, "folder", name=folder_name)
    pw_folder = ET.SubElement(wallet, "folder", name=password_folder)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = sanitize_for_xml(row.get("Title", "").strip())
            url = sanitize_for_xml(row.get("URL", "").strip())
            username = sanitize_for_xml(row.get("Username", "").strip())
            password = sanitize_for_xml(row.get("Password", "").strip())
            notes = sanitize_for_xml(row.get("Notes", "").strip())
            otpauth = sanitize_for_xml(row.get("OTPAuth", "").strip())

            if not title:
                continue

            entry = ET.SubElement(main_folder, "map", name=title)
            if url:
                ET.SubElement(entry, "mapentry", name="URL").text = url
            if username:
                ET.SubElement(entry, "mapentry", name="Username").text = username
            if password:
                ET.SubElement(entry, "mapentry", name="Password").text = password
            if notes:
                ET.SubElement(entry, "mapentry", name="Notes").text = notes
            if otpauth:
                ET.SubElement(entry, "mapentry", name="OTPAuth").text = otpauth

            if password:
                ET.SubElement(pw_folder, "password", name=title).text = password

    return _prettify_xml(wallet)


def _prettify_xml(element):
    """Return a pretty-printed XML string."""
    rough = ET.tostring(element, encoding="unicode")
    reparsed = minidom.parseString(rough)
    pretty = reparsed.toprettyxml(indent="  ")
    lines = [line for line in pretty.splitlines() if line.strip()]
    if lines and lines[0].startswith("<?xml"):
        lines = lines[1:]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(
        description="Convert a password CSV to KDE Wallet or Falkon XML format.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Falkon (default):
    %(prog)s passwords.csv --format falkon > falkon_passwords.xml

  KWallet:
    %(prog)s passwords.csv --format kwallet > kwallet_import.xml
    %(prog)s passwords.csv --format kwallet --folder "Work" > work.xml

After generating the XML, securely delete it:
    shred -u falkon_passwords.xml
        """
    )
    parser.add_argument("csv_file", help="Path to the CSV file to convert")
    parser.add_argument(
        "--format", "-f",
        choices=["falkon", "kwallet"],
        default="falkon",
        help="Output format: falkon or kwallet (default: falkon)"
    )
    parser.add_argument(
        "--folder",
        default="Imported Passwords",
        help="KWallet folder name for map entries (kwallet only, default: \"Imported Passwords\")"
    )
    parser.add_argument(
        "--password-folder",
        default="Passwords",
        help="KWallet folder name for simple password entries (kwallet only, default: \"Passwords\")"
    )
    args = parser.parse_args()

    try:
        if args.format == "falkon":
            xml_output = csv_to_falkon_xml(args.csv_file)
        else:
            xml_output = csv_to_kwallet_xml(args.csv_file, args.folder, args.password_folder)
        sys.stdout.write(xml_output)
    except FileNotFoundError:
        print(f"Error: File not found: {args.csv_file}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
