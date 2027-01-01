FROM condaforge/miniforge3:latest

WORKDIR /app

COPY environment.yaml .
RUN conda env create -f environment.yaml && conda clean -afy

ENV PATH=/opt/conda/envs/f_backapp/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY src ./src

RUN useradd --system --no-create-home app
USER app

EXPOSE 8000
CMD ["uvicorn", "main:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
