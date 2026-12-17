# Portfolio Maker (Python + Streamlit)

Anyone opens the link, enters their details, previews their portfolio and downloads it as an HTML page.

## Run on your computer (Windows PowerShell)

    py -m venv venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    streamlit run app.py

## Put it online (free, gives a public link)

1. Create a GitHub account and a new PUBLIC repository.
2. Upload all files from this folder (NOT the venv folder). Keep the .streamlit folder.
3. Go to https://share.streamlit.io and sign in with GitHub.
4. Click "Create app", pick your repository, branch main, main file app.py.
5. Under "Advanced settings" choose Python 3.12 or 3.13, then click Deploy.
6. Share the https://your-name.streamlit.app link.

## Files

- app.py          sidebar navigation
- sections.py     the pages (Home, Build, Preview, Download)
- data.py         constants and the empty portfolio template
- utils.py        validation, JSON backup, example file reading
- htmlgen.py      builds the downloadable HTML page
- sample_portfolio.json  example data