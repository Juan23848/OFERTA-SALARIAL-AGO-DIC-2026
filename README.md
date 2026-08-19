# Comparador de propuesta salarial AMET TDF

Aplicación Streamlit independiente para comparar la situación salarial actual con la propuesta del acta paritaria del 18 de agosto de 2026.

## Ejecutar localmente

```powershell
python -m streamlit run app.py
```

## Criterio de meses

Los escenarios se muestran por mes de cobro:

- Septiembre: haberes de agosto 2026, FOID a $100.000.
- Octubre: haberes de septiembre 2026, valor índice +1% y Función Docente 239%.
- Noviembre: haberes de octubre 2026, segundo 1% acumulado.
- Diciembre: haberes de noviembre 2026, tercer 1% acumulado.

La restitución de descuentos se muestra solo como información y no se suma automáticamente al neto.
