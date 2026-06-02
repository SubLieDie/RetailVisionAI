import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import datetime

# Настройка страницы
st.set_page_config(page_title="RetailVision AI Dashboard", layout="wide")

st.title("📊 RetailVision AI: Аналитика Магазина")
st.markdown("---")


# Функция подключения к БД
def get_data():
    conn = sqlite3.connect("retail_analytics.db")
    # Читаем данные и сразу парсим даты
    df = pd.read_sql_query("SELECT * FROM events", conn)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    conn.close()
    return df


# Проверка наличия БД
if not os.path.exists("retail_analytics.db"):
    st.error("База данных не найдена. Запустите main.py для сбора данных.")
else:
    df = get_data()

    if df.empty:
        st.warning("В базе данных пока нет событий.")
    else:
        # --- БОКОВАЯ ПАНЕЛЬ (Фильтры) ---
        st.sidebar.header("Фильтры")
        event_types = st.sidebar.multiselect(
            "Тип события",
            options=df['event_type'].unique(),
            default=df['event_type'].unique()
        )

        filtered_df = df[df['event_type'].isin(event_types)]

        # --- ВЕРХНИЕ МЕТРИКИ (KPI) ---
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Всего инцидентов", len(filtered_df))
        with m2:
            peak_time = filtered_df.resample('H', on='timestamp').count().idxmax()[0]
            st.metric("Пиковый час", peak_time.strftime('%H:00'))
        with m3:
            unauthorized = len(filtered_df[filtered_df['event_type'] == 'UNAUTHORIZED_ACCESS'])
            st.metric("Проникновений", unauthorized)

        # --- ГРАФИКИ ---
        st.subheader("📈 Динамика событий во времени")
        # Группируем по минутам для графика
        chart_data = filtered_df.set_index('timestamp').resample('1min').count()['id']
        st.line_chart(chart_data)

        # --- ТАБЛИЦА И ГАЛЕРЕЯ ---
        tab1, tab2 = st.tabs(["📋 Список событий", "🖼️ Галерея инцидентов"])

        with tab1:
            st.dataframe(filtered_df.sort_values(by='timestamp', ascending=False), use_container_width=True)

        with tab2:
            st.subheader("Скриншоты нарушений")
            # Фильтруем только те, где есть путь к картинке
            images_df = filtered_df[filtered_df['image_path'] != ""].sort_values(by='timestamp', ascending=False)

            if images_df.empty:
                st.write("Фотографии нарушений отсутствуют.")
            else:
                # Сетка из 3 колонок
                cols = st.columns(3)
                for i, (idx, row) in enumerate(images_df.iterrows()):
                    with cols[i % 3]:
                        if os.path.exists(row['image_path']):
                            st.image(row['image_path'],
                                     caption=f"{row['event_type']} | {row['timestamp'].strftime('%H:%M:%S')}",
                                     use_column_width=True)
                        else:
                            st.error(f"Файл не найден: {row['image_path']}")

# Кнопка обновления данных
if st.button('Обновить данные'):
    st.rerun()