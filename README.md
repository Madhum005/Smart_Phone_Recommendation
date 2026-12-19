# Smartphone Finder

A Streamlit app that ranks smartphone catalog entries against a user's budget and priorities. Filter by operating system, minimum RAM, and storage, then choose whether recommendations should favor everyday value, photography, gaming, or battery life.

## Features

- Filter the catalog by maximum price, OS, RAM, and storage.
- Rank eligible phones with usage-specific feature weights.
- Explain the relative match score and display the phone specifications used.
- Upload a CSV catalog to replace the bundled sample data.
- Handle invalid catalog columns and empty results with clear messages.

## Project structure

```text
.
├── app.py
├── data/
│   └── phones.csv       # Fictional sample entries for demonstration
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- The bundled demo works offline after installing Python packages.

## Run locally

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies and launch Streamlit:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed in the terminal, usually `http://localhost:8501`.

## Upload your own catalog

Use the CSV uploader in the sidebar. The file must contain these columns:

| Column | Meaning |
| --- | --- |
| `model` | Phone model name |
| `brand` | Manufacturer or brand |
| `price` | Price in one consistent currency |
| `os` | Operating system, such as Android or iOS |
| `ram_gb` | RAM in gigabytes |
| `storage_gb` | Storage in gigabytes |
| `camera_mp` | Main camera resolution in megapixels |
| `battery_mah` | Battery capacity in mAh |
| `rating` | Catalog rating from 0 to 5 |

The app filters first, then calculates relative feature scores across the eligible rows. The score is specific to the uploaded catalog and selected filters; it is not a benchmark or a guarantee of real-world performance.

## Demo data

`data/phones.csv` uses fictional brands and sample specifications so the app runs without an external dataset. Replace it with a verified catalog before using it to compare real phones. Prices and specifications are not current product advice.

## Author

Siva Ranjani
