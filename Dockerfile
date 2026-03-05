FROM python:3.6

RUN apt-get update

COPY . /src

WORKDIR /src

RUN pip install -r requirements.txt

CMD ["python", "app.py"]