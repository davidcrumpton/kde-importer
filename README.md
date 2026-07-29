# 🔑 Password Export Utility (`csv_to_wallet_xml.py`)

This script is a utility designed to convert password entries from a standard browser export CSV file into formats compatible with specific desktop wallet managers: **Falkon** and **KDE Wallet (KWallet)**.

It makes managing credentials easier by providing structured XML files ready for import, eliminating the need for manual data entry.

## ✨ Features

*   📥 **CSV Input:** Reads standardized password export CSV files (e.g., from Chrome or Firefox).
*   🦊 **Falkon Support:** Generates `passwords.xml` formatted for easy import into the Falkon browser's Password Manager.
*   🔐 **KDE Wallet Support:** Generates XML compatible with KWallet (`kwalletmanager5`), allowing organized storage within a specified wallet folder structure.
*   🛡 **CSV Safety:** Handles special characters, cleaning and encoding data for safe inclusion in XML files.

## 🚀 Prerequisites

You must have Python 3 installed on your system to run this script.

```bash
python3 --version
# Should output: Python 3.x.y
```

## ⚙ Usage

The utility is run directly via the command line, requiring the input CSV path and specifying the desired export format using the `--format` flag.

### 📄 Required Input Format

Ensure your source `input.csv` contains at least the following standard column headers:
*   `Title` (Website/Service Name)
*   `URL` (Full website address)
*   `Username` (Login username)
*   `Password` (Secret password)

### 🖥 Command Examples

#### 1. Exporting for Falkon (Default Format)

To convert the CSV to the XML format required by Falkon:

```bash
python3 csv_to_wallet_xml.py input.csv --format falkon > falkon_passwords.xml
```

**Falkon Import Steps:**
1. Open Falkon → Preferences → Password Manager.
2. Click "Import" and select the generated `falkon_passwords.xml` file.

#### 2. Exporting for KWallet (KDE Wallet)

To convert the CSV to XML compatible with KDE Wallet:

**A. Basic Import:**
If you want all entries placed in a standard default folder ("Imported Passwords"):

```bash
python3 csv_to_wallet_xml.py input.csv --format kwallet > kwallet_import.xml
```

**B. Advanced Folder Control:**
You can specify both the main wallet folder name and an internal subfolder where the passwords should reside within KWallet:

```bash
# Usage: script input.csv --format kwallet --folder "New Wallet Name" --subfolder "My Services"
python3 csv_to_wallet_xml.py input.csv --format kwallet --folder "Work Passwords 2024" --subdir "Web Credentials" > kwallet_import.xml
```

**KWallet Import Steps:**
1. Open KWallet Manager (`kwalletmanager5`) and ensure your target wallet is unlocked.
2. Go to File → Import XML.
3. Select the generated `kwallet_import.xml` file.
4. Verify entries appear under the specified folder(s).

---

## ⚠ Security Warning (READ THIS!)

***THE OUTPUT FILES CONTAIN PASSWORDS IN PLAIN TEXT!***

The resulting `.xml` files contain all exported passwords visible in plain text. **DO NOT** leave these files unattended or commit them to version control. After a successful import, you must securely delete the XML file using utilities like `shred`.

Example:
```bash
shred -u kwallet_import.xml
```

## 📚 Notes on Implementation

*   The script utilizes the `--format` argument to determine the target wallet structure (falkon or kwallet).
*   The function `sanitize_for_xml()` ensures that all special characters, control characters, and illegal XML content are cleaned before writing to the output file.
*   For KWallet imports, the optional arguments allow precise placement within the user's existing KWallet structure.

