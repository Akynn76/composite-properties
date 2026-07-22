import streamlit as st
import pandas as pd
import pickle
import os

#  Настройка страницы
st.set_page_config(
    page_title="Прогноз свойств композитов",
    page_icon="",
    layout="wide"
)

st.title("Прогноз конечных свойств композиционных материалов")
st.markdown("Введите все параметры материала для получения прогноза прочности и модуля упругости при растяжении.")

#  ЗАГРУЗКА МОДЕЛЕЙ
@st.cache_resource
def load_models():
    try:
        st.write("Начинаем загрузку модели прочности...")
        with open('models/Прогноз CatBoost прочности.pkl', 'rb') as f:
            model_strength = pickle.load(f)
        st.write("Модель прочности загружена!")

        st.write("Начинаем загрузку модели упругости...")
        with open('models/Прогноз CatBoost модуля упругости.pkl', 'rb') as f:
            model_elastic = pickle.load(f)
        st.write("Модель упругости загружена!")

        return model_strength, model_elastic
    except Exception as e:
        st.error(f"Ошибка загрузки моделей: {e}")
        st.write("Тип ошибки:", type(e))
        import traceback
        st.code(traceback.format_exc())
        return None, None

strength_model, elastic_model = load_models()

#  Блок ввода данных 
with st.form("prediction_form"):
    st.subheader("Введите все параметры материала")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Состав и свойства**")
        matrix_ratio = st.number_input("Соотношение матрица-наполнитель", min_value=0.0, format="%.3f")
        density_kg = st.number_input("Плотность (кг/м3)", min_value=0.0, format="%.1f")
        elastic_modulus = st.number_input("модуль упругости (ГПа)", min_value=0.0, format="%.2f")
        hardener = st.number_input("Количество отвердителя (м.%)", min_value=0.0, format="%.2f")
    
    with col2:
        st.markdown("**Химические и технологические параметры**")
        epoxy_groups = st.number_input("Содержание эпоксидных групп (%)", min_value=0.0, format="%.2f")
        surface_density = st.number_input("Поверхностная плотность (г/м2)", min_value=0.0, format="%.2f")
        resin_consumption = st.number_input("Потребление смолы (г/м2)", min_value=0.0, format="%.2f")
    
    with col3:
        st.markdown("**Параметры нашивки**")
        angle = st.number_input("Угол нашивки (град)", min_value=0.0, format="%.1f")
        step = st.number_input("Шаг нашивки (мм)", min_value=0.0, format="%.2f")
        # ДОБАВЛЕН ПРИЗНАК: Плотность нашивки
        density = st.number_input("Плотность нашивки (г/м2)", min_value=0.0, format="%.2f")
        st.info("Модуль упругости при растяжении и прочность при растяжении будут рассчитаны автоматически")
    
    submitted = st.form_submit_button("Рассчитать свойства")

#  Обработка и прогноз 
if submitted:
    if strength_model is None or elastic_model is None:
        st.error("Модели не загружены. Проверьте файлы в папке 'models'.")
    else:
        try:
            # Подготовка данных (10 признаков)
            input_data = pd.DataFrame([{
                'Соотношение матрица-наполнитель': matrix_ratio,
                'Плотность, кг/м3': density_kg,
                'модуль упругости, ГПа': elastic_modulus,
                'Количество отвердителя, м.%': hardener,
                'Содержание эпоксидных групп,%_2': epoxy_groups,
                'Поверхностная плотность, г/м2': surface_density,
                'Потребление смолы, г/м2': resin_consumption,
                'Угол нашивки, град': angle,
                'Шаг нашивки': step,
                'Плотность нашивки': density  
            }])
            
            # Прогнозирование
            strength_pred = strength_model.predict(input_data)[0]
            elastic_pred = elastic_model.predict(input_data)[0]
            
            # Вывод результатов
            st.subheader("Результаты прогноза")
            
            # Две карточки с результатами
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div style="background: #f0f8ff; border-radius: 15px; padding: 20px; border-left: 5px solid #4CAF50;">
                    <h3 style="color: #2d3748; margin-bottom: 5px;">Прочность при растяжении</h3>
                    <p style="font-size: 42px; font-weight: bold; color: #4CAF50; margin: 0;">
                        {:.2f} <span style="font-size: 18px; font-weight: normal; color: #718096;">МПа</span>
                    </p>
                </div>
                """.format(strength_pred), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style="background: #f0f8ff; border-radius: 15px; padding: 20px; border-left: 5px solid #2196F3;">
                    <h3 style="color: #2d3748; margin-bottom: 5px;">Модуль упругости при растяжении</h3>
                    <p style="font-size: 42px; font-weight: bold; color: #2196F3; margin: 0;">
                        {:.2f} <span style="font-size: 18px; font-weight: normal; color: #718096;">ГПа</span>
                    </p>
                </div>
                """.format(elastic_pred), unsafe_allow_html=True)
            
            # Показываем введенные данные
            with st.expander("Все введенные параметры"):
                st.dataframe(input_data)
                
        except Exception as e:
            st.error(f"Ошибка во время прогноза: {e}")
            st.write("Подробности ошибки:")
            import traceback
            st.code(traceback.format_exc())