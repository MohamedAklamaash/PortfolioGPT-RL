PY := ./venv/bin/python
PIP := ./venv/bin/pip

.PHONY: install data test backtest ablation api web build-web clean

install:
	$(PY) -m venv venv || true
	$(PIP) install -r requirements.txt
	cd frontend && npm install

data:
	$(PY) -c "from utils.assets import ASSET_UNIVERSE; from data.synthetic import generate_panel; from data.data_store import DataStore; s={k:v['type'] for k,v in ASSET_UNIVERSE.items() if k!='CASH'}; p=generate_panel(s,1000,7); st=DataStore(use_synthetic=True); [st.save(k,v) for k,v in p.items()]; print('synthetic panel written')"

test:
	$(PY) -m pytest tests/rigor -q

backtest:
	$(PY) -m training.walk_forward_eval --timesteps 15000

ablation:
	$(PY) -m training.ablation --timesteps 15000

api:
	./venv/bin/uvicorn api.server:app --reload --port 8000

web:
	cd frontend && npm run dev

build-web:
	cd frontend && npm run build

clean:
	rm -rf runs __pycache__ */__pycache__ frontend/dist
