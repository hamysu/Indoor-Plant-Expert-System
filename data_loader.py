import pandas as pd
import streamlit as st

@st.cache_data
def load_data_v2():
    """
    Load dữ liệu từ các file xlsx:
    1. Cây.xlsx          — Danh sách cây cảnh
    2. Triệu chứng.xlsx  — Danh sách triệu chứng
    3. Bệnh.xlsx         — Danh sách bệnh
    4. Tập luật logic.xlsx — Tập luật suy diễn
    5. Đặc tính cây.xlsx   — Đặc tính cây để tư vấn chọn cây
    """
    try:
        # Dữ liệu chẩn đoán bệnh 
        df_plants   = pd.read_excel('Cây.xlsx')
        df_symptoms = pd.read_excel('Triệu chứng.xlsx')
        
        # Đọc file Tập luật logic.xlsx và tìm sheet chứa cột luật
        rules_sheets = pd.read_excel('Tập luật logic.xlsx', sheet_name=None)
        df_rules = None
        for sheet_name, df in rules_sheets.items():
            if 'Danh_Sach_Trieu_Chung' in df.columns or 'Danh_Sac_Trieu_Chung' in df.columns:
                df_rules = df
                break
        if df_rules is None:
            df_rules = pd.read_excel('Tập luật logic.xlsx') 
            
        df_diseases = pd.read_excel('Bệnh.xlsx')

        # Dữ liệu đặc tính cây (tư vấn chọn cây)
        try:
            df_dac_tinh = pd.read_excel('Đặc tính cây.xlsx')
        except FileNotFoundError:
            st.warning(
                "⚠️ Không tìm thấy file `Đặc tính cây.xlsx`. "
                "Tính năng **Tư vấn chọn cây** sẽ không hoạt động. "
                "Vui lòng tạo file `Đặc tính cây.xlsx` "
                "(các cột: `Ma_Cay`, `Nhu_Cau_Nuoc`, `Anh_Sang`, `An_Toan_Thu_Cung`) "
                "và đặt vào cùng thư mục với ứng dụng."
            )
            df_dac_tinh = None
        except Exception as e:
            st.warning(f"⚠️ Không thể đọc file `Đặc tính cây.xlsx`: {e}")
            df_dac_tinh = None

        return df_plants, df_symptoms, df_diseases, df_rules, df_dac_tinh

    except FileNotFoundError as e:
        st.error(
            f"Không tìm thấy file: **{e.filename}**. "
            "Hãy chắc chắn rằng các file đã được lưu đúng định dạng (.xlsx) "
            "và nằm cùng thư mục với ứng dụng."
        )
        return None, None, None, None, None
    except Exception as e:
        st.error(f"Đã xảy ra lỗi khi đọc dữ liệu: {e}")
        return None, None, None, None, None
