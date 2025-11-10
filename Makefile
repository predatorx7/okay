include .env
export

debug:
	echo VENV_PATH=${VENV_PATH}
setup:
	python3 -m venv ${VENV_PATH}
	${VENV_PATH}/bin/pip install -U pip setuptools
	${VENV_PATH}/bin/pip install poetry
	source ${VENV_PATH}/bin/activate
	${VENV_PATH}/bin/pip install --upgrade poetry
	${VENV_PATH}/bin/pip install --upgrade pip
activate:
	source ${VENV_PATH}/bin/activate
	${VENV_PATH}/bin/poetry config virtualenvs.in-project true
	${VENV_PATH}/bin/poetry install
dev:
	poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000
fmt:
	${VENV_PATH}/bin/black .
# 	fastapi dev main