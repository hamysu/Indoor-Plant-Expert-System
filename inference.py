class InferenceEngine:
    def __init__(self, df_rules=None, df_dac_tinh=None):
        """
        Khởi tạo động cơ suy luận.

        Tham số:
            df_rules    (DataFrame | None): Tập luật logic dùng cho suy luận lùi.
                                            Các cột bắt buộc: Ma_Cay, Danh_Sach_Trieu_Chung,
                                            Ma_Benh, Kieu_Luat, CF_Luat.
            df_dac_tinh (DataFrame | None): Bảng đặc tính cây dùng cho suy luận tiến.
                                            Các cột bắt buộc: Ma_Cay, Anh_Sang,
                                            Nhu_Cau_Nuoc, An_Toan_Thu_Cung.
        """
        self.rules    = df_rules
        self.dac_tinh = df_dac_tinh



    def forward_chaining_recommend(
        self,
        anh_sang, nhu_cau_nuoc, thu_cung,
        nhiet_do, khong_gian, kinh_nghiem,
        muc_dich, kich_thuoc, toc_do_lon
    ):
        
        if self.dac_tinh is None:
            return []

        # Ánh xạ các tiêu chí đầu vào với tên cột tương ứng trong df_dac_tinh 
        filters = [
            ('Anh_Sang', anh_sang, 'Ánh sáng'),
            ('Nhu_Cau_Nuoc', nhu_cau_nuoc, 'Nước'),
            ('An_Toan_Thu_Cung', thu_cung, 'An toàn thú cưng'),
            ('Nhiet_Do_Phong', nhiet_do, 'Nhiệt độ phòng'),
            ('Kich_Thuoc_Khong_Gian', khong_gian, 'Không gian'),
            ('Muc_Do_Cham', kinh_nghiem, 'Kinh nghiệm chăm sóc'),
            ('Muc_Dich', muc_dich, 'Mục đích trồng'),
            ('Kich_Thuoc_Cay', kich_thuoc, 'Kích thước cây'),
            ('Toc_Do_Phat_Trien', toc_do_lon, 'Tốc độ phát triển')
        ]

        results = []

        # duyệt qua từng loại cây trong csdl
        for idx, row in self.dac_tinh.iterrows():
            max_score = 0 # số tiêu chí ngdung quan tâm
            match_score = 0 # số tiêu chí khớp với nhu cầu ngdung
            matched_criteria = [] #dsach các tiêu chí khớp
            #ktra từng tiêu chí
            for col, val, friendly_name in filters:
                if val != "Không quan trọng" and col in self.dac_tinh.columns:
                    max_score += 1
                    plant_val = str(row.get(col, "")).strip()
                    if plant_val == val or plant_val == "ALL":
                        match_score += 1
                        matched_criteria.append(friendly_name)

            if max_score == 0:
                match_percentage = 100.0
            else:
                match_percentage = (match_score / max_score) * 100.0

            if match_percentage > 0:
                results.append({
                    'Ma_Cay': row['Ma_Cay'],
                    'Do_Phu_Hop': match_percentage,
                    'Match_Count': match_score,
                    'Max_Count': max_score,
                    'Matched_Criteria': matched_criteria
                })

        results = sorted(results, key=lambda x: x['Do_Phu_Hop'], reverse=True)
        return results



    def backward_chaining_diagnose(self, selected_plant_id, selected_symptom_ids):
        """
        Tham số:
            selected_plant_id    (str)      : Mã cây người dùng đã chọn (ví dụ: 'C01').
            selected_symptom_ids (list[str]): Danh sách mã triệu chứng người dùng
                                              đã chọn (ví dụ: ['T01', 'T03']).
        """
        if self.rules is None:
            return []

        # Chuẩn hóa đầu vào 
        plant_id    = str(selected_plant_id).strip().upper()
        symptom_ids = {str(sid).strip().upper() for sid in selected_symptom_ids}

        raw_results = []  # Thu thập tất cả ứng viên trước khi xếp hạng

        #duyệt qua từng luật
        for _, row in self.rules.iterrows():
            rule_plant = str(row['Ma_Cay']).strip().upper()

            # Kiểm tra 1: Mã cây của luật có khớp với cây người dùng chọn
            rule_plants_list = [p.strip() for p in rule_plant.split(',')]
            if 'ALL' not in rule_plants_list and plant_id not in rule_plants_list:
                continue  

            # Kiểm tra 2: Tính tỷ lệ khớp triệu chứng (CF logic)
            rule_symptoms_raw = str(row['Danh_Sach_Trieu_Chung'])
            rule_req_symptoms = [s.strip().upper() for s in rule_symptoms_raw.split(',')
                                 if s.strip()]
            # dùng len đếm luật này cần bnhieu triệu chưng
            total_required = len(rule_req_symptoms)
            if total_required == 0:
                continue
            # đếm số triệu chứng khớp
            matched_count = len(symptom_ids & set(rule_req_symptoms))

            if matched_count == 0:
                continue 

            # Tính xác suất cuối theo công thức CF
            ratio    = matched_count / total_required
            cf_luat  = float(row.get('CF_Luat', 1.0)) 
            final_cf = ratio * cf_luat

            raw_results.append({
                'Ma_Benh':   row['Ma_Benh'],
                'Kieu_Luat': row['Kieu_Luat'],
                'Xac_Suat':  round(final_cf, 4),
            })

        # Loại bản sao: giữ kết quả CF cao nhất cho mỗi mã bệnh
        best_per_disease = {}
        for item in raw_results:
            ma = item['Ma_Benh']
            if ma not in best_per_disease or item['Xac_Suat'] > best_per_disease[ma]['Xac_Suat']:
                best_per_disease[ma] = item

        # Lọc ngưỡng tối thiểu >= 0.3
        filtered_results = [
            item for item in best_per_disease.values()
            if item['Xac_Suat'] >= 0.3
        ]
        filtered_results.sort(key=lambda x: x['Xac_Suat'], reverse=True)

        return filtered_results[:3]
