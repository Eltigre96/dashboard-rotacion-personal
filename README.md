# 👥 Rotación de personal: ¿quién se va y por qué?

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://rotacion-personal-ibm-hr.streamlit.app)

Dashboard interactivo construido con **Streamlit** a partir del análisis exploratorio de datos (EDA) del dataset
**IBM HR Analytics – Employee Attrition & Performance**.

🔗 **Dashboard publicado:** https://rotacion-personal-ibm-hr.streamlit.app

## Descripción del proyecto

La rotación de personal es un problema costoso para cualquier empresa: cada renuncia obliga a buscar, contratar y
entrenar a una persona nueva, y mientras tanto el equipo trabaja con menos gente. Este proyecto analiza qué
características comparten los empleados que deciden irse, con el fin de saber dónde poner la atención.

Se usó el dataset *IBM HR Analytics – Employee Attrition & Performance* (Kaggle), con información de **1.470 empleados**
y 35 variables: edad, salario, cargo, departamento, horas extra, antigüedad, satisfacción y si el empleado se fue de la
empresa (`Attrition`). Es un dataset de práctica creado por científicos de datos de IBM, y se eligió porque sus
variables son las mismas que se manejan en cualquier área de gestión humana o de supervisión de personal.

El dashboard es la versión para público **no técnico** del EDA realizado en la Tarea 3 del curso: los mismos datos y
las mismas conclusiones, pero presentados de forma interactiva para que un gerente o supervisor pueda explorarlos por
departamento, edad, salario y horas extra.

## Captura de pantalla

![Dashboard funcionando](images/captura_dashboard.png)

## Hallazgos principales

1. **Las horas extra son la señal más fuerte:** de quienes hacen horas extra se fue el 30,5 %, frente al 10,4 % de quienes no las hacen.
2. **Quienes se van ganan menos:** su salario típico es de unos US$ 3.200 al mes, frente a US$ 5.200 de quienes se quedan. La prueba t de Student confirma que la diferencia no es casualidad.
3. **Los jóvenes se van más:** entre los menores de 30 años se fue el 27,9 %, y entre los jóvenes con horas extra, más de la mitad.
4. **Los cargos directivos casi no se van:** de los 114 empleados con los salarios más altos (gerentes y directores), solo se fue el 4,4 %.
5. **Experiencia y salario van de la mano**, sobre todo porque con los años las personas ascienden de nivel; esto muestra una relación, no una causa directa.

## Estructura del repositorio

```
├── app.py                                   # Código del dashboard
├── WA_Fn-UseC_-HR-Employee-Attrition.csv    # Dataset (228 KB)
├── requirements.txt                         # Librerías necesarias
├── .streamlit/config.toml                   # Tema de colores
├── images/captura_dashboard.png             # Captura para este README
└── README.md
```

## Instalación y ejecución local

1. Instala **Python 3.10 o superior**.
2. Clona el repositorio:
   ```bash
   git clone https://github.com/Eltigre96/dashboard-rotacion-personal.git
   cd dashboard-rotacion-personal
   ```
3. (Opcional) Crea y activa un entorno virtual:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```
4. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecuta el dashboard:
   ```bash
   streamlit run app.py
   ```
6. Abre en el navegador: http://localhost:8501

## Fuente de datos

Pavansubhash. (2017). *IBM HR Analytics Employee Attrition & Performance* [Conjunto de datos]. Kaggle.
https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset

## Autor

**Daniel Marin**
Curso: Programación para el Análisis de Datos (203008069) – Grupo 203008069_2
Especialización en Ciencia de Datos y Analítica – Universidad Nacional Abierta y a Distancia (UNAD)
Diciembre de 2026
