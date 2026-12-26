FROM python:3.12-slim

WORKDIR /uygulama
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

# Uygulama root olmayan kullanıcıyla çalışır.
RUN useradd --system uygulama && mkdir /veri && chown uygulama /veri
USER uygulama

# Sunucu yalnız nginx'e açık olduğu için X-Forwarded-For başlığına güvenilir.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*"]
