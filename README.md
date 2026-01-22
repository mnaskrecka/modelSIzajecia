# Streamlit: model SI (S(t), I(t))

## Pliki
- `app.py` – aplikacja Streamlit
- `requirements.txt` – zależności

## Uruchomienie lokalne
1. (Opcjonalnie) utwórz wirtualne środowisko:
   - Windows (PowerShell): `python -m venv .venv` i `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` i `source .venv/bin/activate`

2. Zainstaluj zależności:
   `pip install -r requirements.txt`

3. Uruchom:
   `streamlit run app.py`

## Co można robić w aplikacji
- regulować parametry: β, γ, N
- ustawiać warunki początkowe: S(0), I(0)
- zmieniać horyzont czasu i gęstość punktów
- pobrać wyniki do CSV
