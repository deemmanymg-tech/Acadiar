FROM python:3.11-slim

WORKDIR /app
COPY . /app

# Install base package
RUN python -m pip install --no-cache-dir -e .

# Install ultra-fast dependencies
RUN python -m pip install --no-cache-dir -r requirements-ultra.txt

# Create evidence directory
RUN mkdir -p .evidence/hybrid .evidence/table_tennis .evidence/odds

# Environment variables
ENV SPORTMICRO_API_KEY=${SPORTMICRO_API_KEY}
ENV MONEYLINE_API_KEY=${MONEYLINE_API_KEY}
ENV TOTAL_CREDIT_BUDGET=3222
ENV API_HOST=0.0.0.0
ENV API_PORT=8080

EXPOSE 8080

# Default to ultra-fast main entry point
CMD ["python", "-m", "acadiar.runtime.main", \
     "--sportmicro-key", "${SPORTMICRO_API_KEY}", \
     "--moneyline-key", "${MONEYLINE_API_KEY}", \
     "--host", "${API_HOST}", \
     "--port", "${API_PORT}"]
