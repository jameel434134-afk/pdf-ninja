FROM python:3.10-slim

# Install system dependencies for file conversion tools if needed
RUN apt-get update && apt-get install -y libreoffice unoconv && apt-get clean

WORKDIR /code

COPY requirements.txt /code/

RUN pip install --no-cache-dir -r requirements.txt

COPY . /code/

EXPOSE 7860

CMD ["python", "manage.py", "runserver", "0.0.0.0:7860"]