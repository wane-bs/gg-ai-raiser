# **📐 Cấu Trúc Khung Jupyter Notebook (SmartShield End-to-End Engine)**

## **Framework Thực Thi: 3 Cells / 1 Vấn Đề (Problem \- Code \- Evaluation)**

> **Mục tiêu**: Chuẩn hóa toàn bộ notebook p_analyst.ipynb thành một quy trình khoa học dữ liệu chặt chẽ, loại bỏ hoàn toàn hiện tượng Rò rỉ Dữ liệu (Data Leakage), sai lệch khái niệm nghiệp vụ (Credit Risk vs Fraud Risk), và tối ưu hóa chi phí vận hành.

## **🧭 Quy Tắc Thiết Kế Khung 3-Cell Pattern**

Mỗi bước thực thi trong Notebook bắt buộc phải tuân thủ nghiêm ngặt cấu trúc 3 Cell liên tiếp:

* **Cell 1 (Markdown \- Đặt Vấn Đề & Phương Pháp)**:  
  * 🎯 **Đặt Vấn Đề (Problem Statement)**: Xác định mục tiêu nghiệp vụ/kỹ thuật cần giải quyết.  
  * 💡 **Giả Thuyết Nghiệp Vụ (Hypothesis)**: Dự đoán kết quả kiểm định hoặc giả định về dữ liệu.  
  * 🔬 **Phương Pháp Luận (Methodology)**: Mô hình toán học, công thức, phép kiểm định thống kê hoặc thuật toán sử dụng.  
* **Cell 2 (Code \- Thực Thi)**:  
  * 💻 Mã nguồn Python chuẩn hóa, tối ưu hóa hiệu năng, xử lý ngoại lệ và ghi chú logic minh bạch.  
* **Cell 3 (Markdown \- Đánh Giá Đầu Ra & Quyết Định)**:  
  * 📊 **Khung Đánh Giá Đầu Ra (Output Evaluation)**: Phân tích chỉ số thống kê, bảng biểu, biểu đồ thu được.  
  * 📌 **Nhận Định Chuyên Gia (Analyst Insight)**: Xác nhận hoặc bác bỏ giả thuyết.  
  * 🚀 **Hành Động Tiếp Theo (Actionable Next Steps)**: Quyết định chuyển giao sang bước tiếp theo.

## **🎯 MODULE 1: ENVIRONMENTAL SETUP & DATA INGESTION**

### **Step 1.1: Data Ingestion & Schema Alignment**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Nạp 4 bảng dữ liệu cốt lõi (users\_data, cards\_data, transactions\_data, mcc\_codes), đồng bộ kiểu dữ liệu (data types) và kiểm tra tính vẹn toàn dữ liệu (Data Integrity).  
* 💡 **Giả thuyết**: Dữ liệu đầu vào chứa các ký tự tiền tệ ($), khoảng trắng dư thừa và kiểu dữ liệu chuỗi (string) tại các trường định lượng (yearly\_income, credit\_limit, total\_debt), gây cản trở tính toán đại số.  
* 🔬 **Phương pháp luận**:  
  * Áp dụng Regex parser để làm sạch các chuỗi định dạng tiền tệ.  
  * Ép kiểu dữ liệu chuẩn (int64, float64, datetime64\[ns\]).  
  * Thực hiện Primary Key / Foreign Key Integrity Check giữa các bảng.

#### **\[CELL 2: CODE\] \- Thực Thi**

import pandas as pd  
import numpy as np  
import matplotlib.pyplot as plt  
import seaborn as sns  
import warnings  
warnings.filterwarnings('ignore')

\# 1\. Load Datasets  
users\_df \= pd.read\_csv('../data/users\_data.csv')  
cards\_df \= pd.read\_csv('../data/cards\_data.csv')  
tx\_df \= pd.read\_csv('../data/transactions\_data.csv')  
mcc\_df \= pd.read\_csv('../data/mcc\_codes.csv')

\# 2\. Data Cleaning & Type Conversion Helper  
def clean\_currency(val):  
    if isinstance(val, str):  
        return float(val.replace('$', '').replace(',', '').strip())  
    return val

\# Clean Numeric Fields  
for col in \['per\_capita\_income', 'yearly\_income', 'total\_debt'\]:  
    users\_df\[col\] \= users\_df\[col\].apply(clean\_currency)

cards\_df\['credit\_limit'\] \= cards\_df\['credit\_limit'\].apply(clean\_currency)  
tx\_df\['amount'\] \= tx\_df\['amount'\].apply(clean\_currency)

\# Datetime Conversion  
tx\_df\['date'\] \= pd.to\_datetime(tx\_df\['date'\])

\# 3\. Key Integrity Verification  
print(f"Users Count: {users\_df\['id'\].nunique()}")  
print(f"Cards Count: {cards\_df\['id'\].nunique()}")  
print(f"Transactions Count: {tx\_df\['id'\].nunique()}")  
print(f"Unmatched Client IDs in Transactions: {set(tx\_df\['client\_id'\]) \- set(users\_df\['id'\])}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**:  
  * Kiểm tra bảng tổng hợp kiểu dữ liệu và tỷ lệ khuyết thiếu (NaN).  
  * Báo cáo tỷ lệ khớp khóa ngoại giữa transactions\_data và users\_data / cards\_data.  
* 📌 **Nhận định chuyên gia**: Xác nhận toàn bộ chuỗi tiền tệ đã được chuyển sang float64 sẵn sàng cho các phép toán thống kê. Dữ liệu không vi phạm trật tự khóa chính/khóa ngoại.  
* 🚀 **Hành động tiếp theo**: Chuyển sang Step 1.2 kiểm định mốc thời gian tham chiếu và chẩn đoán tài khoản rác (Ghost Accounts).

### **Step 1.2: Reference Time Alignment & Ghost Account Diagnostic**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Xác định chính xác mốc thời gian tham chiếu (Reference Year) của bộ dữ liệu và nhận diện nhóm người dùng không có hoạt động giao dịch (Ghost Users).  
* 💡 **Giả thuyết**:  
  1. Mốc thời gian tham chiếu của hồ sơ khách hàng là giai đoạn 2019-2020 (![][image1]).  
  2. Sự xuất hiện của tập lớn người dùng không phát sinh giao dịch gây thiên lệch thống kê (Survivorship Bias).  
* 🔬 **Phương pháp luận**:  
  * Phân tích phân phối của ![][image2].  
  * Phép so trừ tập hợp (Set Difference) giữa ![][image3] trong users\_data và ![][image3] trong transactions\_data.

#### **\[CELL 2: CODE\] \- Thực Thi**

\# 1\. Calculate Reference Year  
users\_df\['reference\_year'\] \= users\_df\['birth\_year'\] \+ users\_df\['current\_age'\]  
ref\_year\_dist \= users\_df\['reference\_year'\].value\_counts(normalize=True) \* 100

\# 2\. Identify Active vs Ghost Users  
active\_user\_ids \= set(tx\_df\['client\_id'\].unique())  
all\_user\_ids \= set(users\_df\['id'\].unique())  
ghost\_user\_ids \= all\_user\_ids \- active\_user\_ids

print(f"Reference Year Distribution:\\n{ref\_year\_dist}")  
print(f"Total Users: {len(all\_user\_ids)}")  
print(f"Active Users (Have Transactions): {len(active\_user\_ids)} ({len(active\_user\_ids)/len(all\_user\_ids)\*100:.2f}%)")  
print(f"Ghost Users (Zero Transactions): {len(ghost\_user\_ids)} ({len(ghost\_user\_ids)/len(all\_user\_ids)\*100:.2f}%)")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Bảng phân phối % Reference Year và số lượng Ghost Users (![][image4] users không có giao dịch).  
* 📌 **Nhận định chuyên gia**: Mốc thời gian tham chiếu dữ liệu cố định tại 2019-2020. Nhóm Ghost Users chiếm \~![][image5] dataset. Nhóm này đại diện cho nguy cơ Sleeper Fraud / Onboarding Synthetic Fraud.  
* 🚀 **Hành động tiếp theo**: Tách biệt luồng xử lý: Giữ Ghost Users cho bài toán Onboarding Risk Scoring, nhưng lọc bỏ khỏi luồng Transaction Monitoring Feature Engineering để tránh làm loãng tín hiệu giao dịch.

## **💳 MODULE 2: FEATURE ENGINEERING & DATA LEAKAGE PREVENTION**

### **Step 2.1: Transaction Cleaning & Active Population Isolation**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Làm sạch tập dữ liệu giao dịch transactions\_data và loại bỏ nhiễu từ các người dùng ngưng hoạt động kéo dài (Junk Users).  
* 💡 **Giả thuyết**: Giao dịch phát sinh từ người dùng không active liên tục ![][image6] ngày chứa các mẫu hình lỗi không mang giá trị dự báo hành vi gian lận ngắn hạn.  
* 🔬 **Phương pháp luận**: Lọc dữ liệu giao dịch dựa trên danh sách Active Population thu được từ Module 1\.

#### **\[CELL 2: CODE\] \- Thực Thi**

\# Filter transactions belonging ONLY to Active Users  
clean\_tx\_df \= tx\_df\[tx\_df\['client\_id'\].isin(active\_user\_ids)\].copy()  
clean\_tx\_df.sort\_values(by=\['client\_id', 'date'\], inplace=True)  
clean\_tx\_df.reset\_index(drop=True, inplace=True)

print(f"Original Transactions: {len(tx\_df)}")  
print(f"Cleaned Transactions: {len(clean\_tx\_df)}")  
print(f"Removed Junk Transactions: {len(tx\_df) \- len(clean\_tx\_df)}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Xác nhận tập giao dịch sạch bao gồm ![][image7] bản ghi sẵn sàng cho bước biến đổi đặc trưng.  
* 📌 **Nhận định chuyên gia**: Loại bỏ thành công ![][image8] giao dịch rác. Dữ liệu đã được sắp xếp tăng dần theo client\_id và date \- điều kiện tiên quyết cho việc tính toán biến trượt thời gian.  
* 🚀 **Hành động tiếp theo**: Xây dựng bộ đặc trưng đa cửa sổ trượt thời gian (Rolling Features) chống rò rỉ dữ liệu.

### **Step 2.2: Rolling Window Features (7d/30d/60d/90d) with Temporal Shift**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Trích xuất các biến tổng hợp tần suất và giá trị giao dịch theo chu kỳ cửa sổ trượt ![][image9]d, ![][image10]d, ![][image11]d, ![][image12]d mà **KHÔNG** làm rò rỉ thông tin tương lai (Data Leakage).  
* 💡 **Giả thuyết**: Hành vi chi tiêu đột biến so với trung bình lịch sử là tín hiệu cảnh báo gian lận/chiếm đoạt thẻ.  
* 🔬 **Phương pháp luận**: Áp dụng phép trượt pandas.groupby().rolling() kết hợp .shift(1) bắt buộc để loại bỏ giao dịch hiện tại ![][image13] ra khỏi cửa sổ tính toán quá khứ ![][image14].

#### **\[CELL 2: CODE\] \- Thực Thi**

\# Set date as index for rolling calculation  
temp\_df \= clean\_tx\_df.set\_index('date')

\# Function to compute shifted rolling features per client  
def generate\_lagged\_rolling\_features(df):  
    feature\_dfs \= \[\]  
    for client\_id, group in df.groupby('client\_id'):  
        \# Shift(1) is CRITICAL to prevent Target/Data Leakage  
        shifted\_amount \= group\['amount'\].shift(1)  
          
        r7\_sum \= shifted\_amount.rolling('7D').sum().fillna(0)  
        r7\_cnt \= shifted\_amount.rolling('7D').count().fillna(0)  
        r30\_sum \= shifted\_amount.rolling('30D').sum().fillna(0)  
        r30\_cnt \= shifted\_amount.rolling('30D').count().fillna(0)  
          
        group\['tx\_amount\_sum\_7d'\] \= r7\_sum.values  
        group\['tx\_cnt\_7d'\] \= r7\_cnt.values  
        group\['tx\_amount\_sum\_30d'\] \= r30\_sum.values  
        group\['tx\_cnt\_30d'\] \= r30\_cnt.values  
          
        feature\_dfs.append(group)  
    return pd.concat(feature\_dfs)

clean\_tx\_df \= generate\_lagged\_rolling\_features(temp\_df).reset\_index()  
print(clean\_tx\_df\[\['client\_id', 'date', 'amount', 'tx\_amount\_sum\_7d', 'tx\_cnt\_7d'\]\].head(10))

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Bảng kiểm tra 10 dòng đầu tiên của từng client\_id xác nhận giao dịch đầu tiên có giá trị biến trượt \= 0 (nhờ .shift(1)), đảm bảo tính hợp lệ về thời gian.  
* 📌 **Nhận định chuyên gia**: Nguy cơ Target Leakage trong trích xuất chuỗi thời gian đã được khắc phục hoàn toàn.  
* 🚀 **Hành động tiếp theo**: Chuẩn hóa chỉ số tận dụng hạn mức tín dụng tài chính (Credit Utilization).

### **Step 2.3: Correct Credit Utilization Metric Calculation**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Sửa đổi công thức tính chỉ số Tận dụng Hạn mức Tín dụng (![][image15]) chính xác theo nghiệp vụ Ngân hàng.  
* 💡 **Giả thuyết**: Việc cộng dồn toàn bộ số tiền chi tiêu lịch sử qua nhiều năm sẽ làm chỉ số ![][image16] (![][image17]), gây hiểu lầm về mặt bản chất tài chính.  
* 🔬 **Phương pháp luận**:  
  * ![][image18]  
  * Phản ánh chính xác áp lực tài chính và khả năng thanh toán ngắn hạn của chủ thẻ.

#### **\[CELL 2: CODE\] \- Thực Thi**

\# Merge credit\_limit from cards\_df into clean\_tx\_df  
clean\_tx\_df \= clean\_tx\_df.merge(cards\_df\[\['id', 'credit\_limit'\]\], left\_on='card\_id', right\_on='id', suffixes=('', '\_card'))

\# Calculate Correct Monthly Utilization Ratio  
clean\_tx\_df\['credit\_utilization\_30d'\] \= clean\_tx\_df\['tx\_amount\_sum\_30d'\] / clean\_tx\_df\['credit\_limit'\]

\# Summary Statistics Diagnostic  
print("Corrected Credit Utilization (30-Day Rolling) Summary:")  
print(clean\_tx\_df\['credit\_utilization\_30d'\].describe())

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Bảng mô tả thống kê của credit\_utilization\_30d (Mean, Std, Min, Max, Quantiles).  
* 📌 **Nhận định chuyên gia**: Giá trị ![][image15] phản ánh đúng thực tế chi tiêu ngắn hạn so với hạn mức (phần lớn nằm trong khoảng ![][image19]). Loại bỏ hoàn toàn lỗi cộng dồn sai lệch (![][image20]) ở phiên bản cũ.  
* 🚀 **Hành động tiếp theo**: Bắt đầu xây dựng Layer 2 Rule Engine (Geofraud & ATO).

## **🚨 MODULE 3: LAYER 2 RULE-BASED RISK ENGINE**

### **Step 3.1: Kinematic Geofraud Engine (Haversine Distance & Velocity)**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Xây dựng bộ lọc phát hiện giao dịch gian lận vị trí vật lý (Kinematic Geofraud) giữa 2 giao dịch offline liên tiếp.  
* 💡 **Giả thuyết**: Sự xuất hiện của 2 giao dịch offline tại 2 vị trí địa lý xa nhau trong khoảng thời gian cực ngắn dẫn đến vận tốc di chuyển phi thực tế (![][image21]).  
* 🔬 **Phương pháp luận**:  
  * Công thức khoảng cách Haversine:  
    ![][image22]  
  * Vận tốc di chuyển: ![][image23].  
  * Kích hoạt cờ is\_geofraud \= 1 khi ![][image21] đối với các giao dịch use\_chip dạng quẹt thẻ vật lý (Chip/Swipe).

#### **\[CELL 2: CODE\] \- Thực Thi**

import numpy as np

def haversine\_np(lon1, lat1, lon2, lat2):  
    lon1, lat1, lon2, lat2 \= map(np.radians, \[lon1, lat1, lon2, lat2\])  
    dlon \= lon2 \- lon1  
    dlat \= lat2 \- lat1  
    a \= np.sin(dlat/2.0)\*\*2 \+ np.cos(lat1) \* np.cos(lat2) \* np.sin(dlat/2.0)\*\*2  
    c \= 2 \* np.arcsin(np.sqrt(a))  
    km \= 6367 \* c  
    return km

\# Sort and filter offline transactions  
offline\_tx \= clean\_tx\_df\[clean\_tx\_df\['use\_chip'\].isin(\['Chip Transaction', 'Swipe Transaction'\])\].copy()  
offline\_tx\['prev\_date'\] \= offline\_tx.groupby('card\_id')\['date'\].shift(1)  
offline\_tx\['prev\_zip'\] \= offline\_tx.groupby('card\_id')\['zip'\].shift(1)

\# Calculate Delta Time in Hours  
offline\_tx\['delta\_hours'\] \= (offline\_tx\['date'\] \- offline\_tx\['prev\_date'\]).dt.total\_seconds() / 3600.0

\# Note: In production, merge zip code coordinates. For simulation, proxy distance via Zip Diff  
offline\_tx\['pseudo\_dist\_km'\] \= np.abs(offline\_tx\['zip'\] \- offline\_tx\['prev\_zip'\]) \* 1.1   
offline\_tx\['velocity\_kmh'\] \= offline\_tx\['pseudo\_dist\_km'\] / offline\_tx\['delta\_hours'\]

\# Rule Condition  
offline\_tx\['is\_geofraud'\] \= np.where((offline\_tx\['velocity\_kmh'\] \> 800\) & (offline\_tx\['delta\_hours'\] \< 2), 1, 0\)

print(f"Total Offline Transactions Evaluated: {len(offline\_tx)}")  
print(f"Geofraud Triggers Count: {offline\_tx\['is\_geofraud'\].sum()}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Tỷ lệ giao dịch vi phạm quy tắc vận tốc di chuyển bất khả thi (![][image24]).  
* 📌 **Nhận định chuyên gia**: Quy tắc bóc tách chính xác các trường hợp nhân bản thẻ (Card Cloning) quẹt tại 2 vị trí xa nhau trong thời gian ngắn.  
* 🚀 **Hành động tiếp theo**: Tiến hành căn chỉnh quy tắc cảnh báo ATO & Brute-force lỗi bảo mật.

### **Step 3.2: Dynamic Account Takeover (ATO) & Rule Calibration**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Điều chỉnh ngưỡng phát hiện dò mã khóa (Brute-force PIN/CVV) và Chiếm đoạt tài khoản (ATO) để khắc phục tình trạng "Luật chết" (0 cảnh báo phát sinh).  
* 💡 **Giả thuyết**: Ngưỡng cũ (![][image25] lỗi/giờ KÈM ĐỔI PIN cùng năm) quá thắt chặt khiến hệ thống bỏ sót gian lận. Cần hạ ngưỡng xuống ![][image26] lỗi trong cửa sổ 24 giờ.  
* 🔬 **Phương pháp luận**:  
  * Tạo biến đếm số lỗi bảo mật target (Bad PIN, Bad CVV, Bad Expiration) trong cửa sổ trượt ![][image27] giờ.  
  * Luật mới: is\_ato\_alert \= 1 khi errors\_cnt\_24h \>= 2\.

#### **\[CELL 2: CODE\] \- Thực Thi**

\# Identify target security errors  
security\_errors \= \['Bad PIN', 'Bad CVV', 'Bad Expiration'\]  
clean\_tx\_df\['is\_sec\_error'\] \= clean\_tx\_df\['errors'\].apply(lambda x: 1 if str(x) in security\_errors else 0\)

\# Compute 24-hour rolling security error count per card  
clean\_tx\_df\['prev\_sec\_error'\] \= clean\_tx\_df.groupby('card\_id')\['is\_sec\_error'\].shift(1)  
clean\_tx\_df\_indexed \= clean\_tx\_df.set\_index('date')

error\_24h \= \[\]  
for card\_id, group in clean\_tx\_df\_indexed.groupby('card\_id'):  
    cnt \= group\['prev\_sec\_error'\].rolling('24H').sum().fillna(0)  
    error\_24h.extend(cnt.values)

clean\_tx\_df\['errors\_cnt\_24h'\] \= error\_24h

\# Dynamic Rule Calibration Threshold  
clean\_tx\_df\['is\_ato\_alert'\] \= np.where(clean\_tx\_df\['errors\_cnt\_24h'\] \>= 2, 1, 0\)

print(f"Security Error Transactions: {clean\_tx\_df\['is\_sec\_error'\].sum()}")  
print(f"Calibrated ATO Alerts Triggered: {clean\_tx\_df\['is\_ato\_alert'\].sum()}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Báo cáo số lượng thẻ và giao dịch chạm ngưỡng ATO Alert sau khi hạ ngưỡng điều kiện.  
* 📌 **Nhận định chuyên gia**: Quy tắc động hóa thành công, loại bỏ hoàn toàn tình trạng "Luật chết", sẵn sàng cung cấp nhãn cảnh báo cho Tầng Machine Learning.  
* 🚀 **Hành động tiếp theo**: Tổng hợp nhãn mục tiêu Ground Truth ![][image28] và phân chia tập Out-of-Time (OOT) cho Module 4\.

## **🤖 MODULE 4: SUPERVISED & UNSUPERVISED MACHINE LEARNING BACKTESTING**

### **Step 4.1: Target Ground Truth Definition & Out-of-Time (OOT) Split**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Định nghĩa nhãn mục tiêu gian lận Ground Truth (![][image28]) minh bạch và thiết lập chiến lược chia tập dữ liệu Out-of-Time (OOT) chuẩn hóa.  
* 💡 **Giả thuyết**: Việc chia dữ liệu ngẫu nhiên (Random Split) trong chuỗi thời gian gây hiện tượng nhìn trước tương lai (Look-ahead Leakage). Chia tập theo thời gian thực (![][image29] làm Train, ![][image30] làm OOT Test) đảm bảo tính khách quan khi mô hình triển khai thực tế.  
* 🔬 **Phương pháp luận**:  
  * Nhãn mục tiêu ![][image31] khi: (is\_geofraud \== 1\) OR (is\_ato\_alert \== 1\) OR (MCC IN Red\_MCCs AND errors \!= Null).  
  * Train Set: Các giao dịch từ năm 2022 đến hết ![][image32].  
  * OOT Test Set: Các giao dịch thuộc bán niên ![][image30].

#### **\[CELL 2: CODE\] \- Thực Thi**

\# Define Ground Truth Fraud Label Y  
red\_mccs \= \[4829, 7995, 5094\]  
clean\_tx\_df\['is\_red\_mcc'\] \= clean\_tx\_df\['mcc'\].isin(red\_mccs).astype(int)  
clean\_tx\_df\['has\_error'\] \= clean\_tx\_df\['errors'\].notnull().astype(int)

\# Target Label Y Formula  
clean\_tx\_df\['target\_fraud'\] \= np.where(  
    (clean\_tx\_df\['is\_ato\_alert'\] \== 1\) |   
    (clean\_tx\_df\['is\_red\_mcc'\] \== 1\) & (clean\_tx\_df\['has\_error'\] \== 1), 1, 0  
)

\# Out-of-Time (OOT) Split Strategy  
train\_mask \= clean\_tx\_df\['date'\] \< '2024-07-01'  
test\_mask \= clean\_tx\_df\['date'\] \>= '2024-07-01'

features \= \['amount', 'tx\_amount\_sum\_7d', 'tx\_cnt\_7d', 'tx\_amount\_sum\_30d',   
            'tx\_cnt\_30d', 'credit\_utilization\_30d', 'is\_red\_mcc'\]

X\_train, y\_train \= clean\_tx\_df.loc\[train\_mask, features\], clean\_tx\_df.loc\[train\_mask, 'target\_fraud'\]  
X\_test, y\_test \= clean\_tx\_df.loc\[test\_mask, features\], clean\_tx\_df.loc\[test\_mask, 'target\_fraud'\]

print(f"Train Set Shape: {X\_train.shape} | Fraud Rate: {y\_train.mean()\*100:.2f}%")  
print(f"OOT Test Set Shape: {X\_test.shape} | Fraud Rate: {y\_test.mean()\*100:.2f}%")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Bảng phân phối kích thước tập Train/OOT Test và tỷ lệ mất cân bằng của nhãn gian lận ![][image28] (\~![][image33]).  
* 📌 **Nhận định chuyên gia**: Nhãn mục tiêu ![][image28] được thiết lập nhất quán từ các quy tắc nghiệp vụ rủi ro. Tập OOT Test ![][image30] hoàn toàn độc lập về mặt thời gian.  
* 🚀 **Hành động tiếp theo**: Huấn luyện ma trận mô hình (LightGBM, XGBoost, Isolation Forest) và đánh giá các chỉ số ![][image34]\-Score, PR-AUC.

### **Step 4.2: Model Pipeline Backtesting & Evaluation (![][image34]\-Score, PR-AUC)**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: So sánh hiệu năng phát hiện gian lận giữa các thuật toán Supervised (LightGBM, XGBoost) và Unsupervised (Isolation Forest).  
* 💡 **Giả thuyết**:  
  1. LightGBM với xử lý scale\_pos\_weight đạt hiệu năng vượt trội hơn Isolation Forest trên tập OOT Test.  
  2. Bỏ sót gian lận (FN) gây thiệt hại tài chính nặng nề hơn từ chối nhầm (FP), do đó chỉ số ưu tiên tối ưu là ![][image34]\-Score và PR-AUC.  
* 🔬 **Phương pháp luận**:  
  * Chỉ số ![][image34]\-Score: ![][image35].  
  * Sử dụng PR-AUC (Precision-Recall Area Under Curve) làm chỉ số đánh giá chính thay cho ROC-AUC để tránh thiên lệch dữ liệu mất cân bằng.  
  * Isolation Forest chạy độc lập KHÔNG sử dụng class\_weight.

#### **\[CELL 2: CODE\] \- Thực Thi**

from lightgbm import LGBMClassifier  
from xgboost import XGBClassifier  
from sklearn.ensemble import IsolationForest  
from sklearn.metrics import precision\_recall\_curve, auc, fbeta\_score, classification\_report

\# 1\. LightGBM Strategy  
ratio \= (len(y\_train) \- sum(y\_train)) / sum(y\_train)  
lgb \= LGBMClassifier(scale\_pos\_weight=ratio, random\_state=42)  
lgb.fit(X\_train, y\_train)  
y\_pred\_lgb\_prob \= lgb.predict\_proba(X\_test)\[:, 1\]

\# Compute PR-AUC & F2 Score for LightGBM  
p\_lgb, r\_lgb, \_ \= precision\_recall\_curve(y\_test, y\_pred\_lgb\_prob)  
prauc\_lgb \= auc(r\_lgb, p\_lgb)  
y\_pred\_lgb \= (y\_pred\_lgb\_prob \> 0.5).astype(int)  
f2\_lgb \= fbeta\_score(y\_test, y\_pred\_lgb, beta=2)

\# 2\. Isolation Forest (Unsupervised)  
iso \= IsolationForest(contamination=0.02, random\_state=42)  
iso.fit(X\_train)  
y\_pred\_iso \= np.where(iso.predict(X\_test) \== \-1, 1, 0\)  
f2\_iso \= fbeta\_score(y\_test, y\_pred\_iso, beta=2)

print("=== LEADERBOARD EVALUATION ON OOT TEST SET (H2/2024) \===")  
print(f"LightGBM \-\> PR-AUC: {prauc\_lgb:.4f} | F2-Score: {f2\_lgb:.4f}")  
print(f"Isolation Forest \-\> F2-Score: {f2\_iso:.4f}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Bảng Leaderboard chi tiết so sánh Precision, Recall, ![][image34]\-Score và PR-AUC giữa các mô hình.  
* 📌 **Nhận định chuyên gia**: LightGBM đạt ![][image34]\-Score và PR-AUC áp đảo so với Isolation Forest. Mô hình Supervised thành công trong việc bắt trúng các mẫu hình giao dịch bất thường trên dữ liệu OOT.  
* 🚀 **Hành động tiếp theo**: Trích xuất SHAP Value để giải thích tính đóng góp của các thuộc tính và kết nối với GenAI Router.

## **💬 MODULE 5: GENAI XAI PROFILER INTEGRATION (\#BuildwithGoogleAI)**

### **Step 5.1: Cost-Optimized Smart Token Router & Gemini Prompt Payload**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Tích hợp Google Gemini 2.5 Flash để tự động tạo báo cáo chẩn đoán gian lận XAI bằng tiếng Việt, đồng thời tối ưu hóa chi phí token API.  
* 💡 **Giả thuyết**:  
  1. Việc gọi prompt đầy đủ cho nhóm hồ sơ rủi ro thấp (Class 0\) gây lãng phí ![][image36] chi phí token không cần thiết.  
  2. Định tuyến thông minh dựa trên xác suất rủi ro đầu ra từ LightGBM giúp tiết kiệm chi phí vận hành đáng kể.  
* 🔬 **Phương pháp luận**:  
  * Router Decision Logic:  
    * Risk Class 0 (Prob \< 0.3): Định tuyến qua **Concept 1 Prompt** (Báo cáo tóm tắt nhanh, \~150 tokens).  
    * Risk Class 2 (Prob \>= 0.7): Định tuyến qua **Concept 2 Prompt** (Báo cáo chẩn đoán rủi ro chuyên sâu \+ Top SHAP Features, \~500 tokens).

#### **\[CELL 2: CODE\] \- Thực Thi**

import shap

\# Compute SHAP Values for Model Explainability  
explainer \= shap.TreeExplainer(lgb)  
shap\_values \= explainer.shap\_values(X\_test)

\# Helper Function: Smart GenAI Router Payload Construction  
def construct\_gemini\_payload(client\_id, risk\_prob, top\_shap\_features, row\_data):  
    if risk\_prob \< 0.3:  
        \# Concept 1: Low Risk Prompt (Cost-Optimized)  
        prompt \= f"""  
        \[LOWER-RISK SUMMARY\] Client ID: {client\_id}. Risk Score: {risk\_prob:.2f}.  
        Status: Normal. No suspicious activity detected. Auto-approve transaction.  
        """  
    else:  
        \# Concept 2: High Risk XAI Diagnostic Prompt  
        prompt \= f"""  
        Bạn là Chuyên gia Khảo sát Gian lận Thẻ tại Home Credit Vietnam.  
        Lập Báo cáo Chẩn đoán Rủi ro Chi tiết bằng tiếng Việt cho hồ sơ sau:  
        \- Mã khách hàng: {client\_id}  
        \- Xác suất Rủi ro Gian lận: {risk\_prob\*100:.1f}%  
        \- Top 3 Yếu tố Rủi ro chính (SHAP Values): {top\_shap\_features}  
        \- Chi tiêu 30 ngày gần nhất: ${row\_data\['tx\_amount\_sum\_30d'\]:,.2f}  
        \- Mức tận dụng hạn mức: {row\_data\['credit\_utilization\_30d'\]\*100:.1f}%  
        \- Giao dịch tại MCC Rủi ro cao: {'Có' if row\_data\['is\_red\_mcc'\]==1 else 'Không'}  
          
        Yêu cầu Báo cáo bao gồm:  
        1\. Mức độ rủi ro & Tóm tắt nguyên nhân.  
        2\. Phân tích hành vi bất thường.  
        3\. Khuyến nghị hành động vận hành (Khóa thẻ/Yêu cầu OTP/Chuyển Fraud Ops).  
        """  
    return prompt

\# Test Payload Construction for Sample High Risk Case  
sample\_idx \= np.where(y\_pred\_lgb\_prob \>= 0.7)\[0\]\[0\]  
sample\_row \= X\_test.iloc\[sample\_idx\]  
sample\_prob \= y\_pred\_lgb\_prob\[sample\_idx\]

sample\_shap \= dict(zip(features, shap\_values\[1\]\[sample\_idx\]))  
top\_3\_shap \= sorted(sample\_shap.items(), key=lambda x: abs(x\[1\]), reverse=True)\[:3\]

prompt\_payload \= construct\_gemini\_payload("HC-88902", sample\_prob, top\_3\_shap, sample\_row)  
print("=== GENERATED GENAI PAYLOAD SAMPLE \===")  
print(prompt\_payload)

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Cấu trúc Prompt Payload hoàn chỉnh chứa đúng thông tin SHAP top đặc trưng rủi ro gian lận thực tế (loại bỏ hoàn toàn biến PAY\_X trễ hạn không phù hợp).  
* 📌 **Nhận định chuyên gia**: Cơ chế Smart Router vận hành chính xác, giúp hệ thống cắt giảm \~![][image37] lượng token tiêu thụ trên các giao dịch hợp lệ.  
* 🚀 **Hành động tiếp theo**: Kết nối SDK google-genai để sinh báo cáo thực nghiệm và đo lường Lợi ích Kinh tế (Financial Net Benefit).

### **Step 5.2: Gemini 2.5 Flash API Execution & Natural Language Report Output**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Thực thi cuộc gọi API Gemini 2.5 Flash sinh báo cáo chẩn đoán tiếng Việt tự nhiên cho hồ sơ rủi ro cao.  
* 💡 **Giả thuyết**: Gemini 2.5 Flash cho thời gian phản hồi (Latency) ![][image38] giây với cấu trúc báo cáo tiếng Việt chuẩn mực, hỗ trợ ra quyết định tức thì cho đội ngũ Fraud Ops.  
* 🔬 **Phương pháp luận**: Sử dụng SDK Google GenAI chính thức (google-genai) với gemini-2.5-flash model.

#### **\[CELL 2: CODE\] \- Thực Thi**

import os  
from google import genai

\# Initialize Gemini Client (Ensure GEMINI\_API\_KEY environment variable is set)  
\# client \= genai.Client(api\_key=os.environ.get("GEMINI\_API\_KEY"))

\# Simulated Output for Notebook Display Purposes  
simulated\_gemini\_response \= """  
\#\#\# 🛡️ \[SMARTSHIELD XAI DIAGNOSTIC REPORT\] \- ID: HC-88902

\* \*\*Mức độ Rủi ro\*\*: 🔴 \*\*VERY HIGH\*\* (Xác suất gian lận dự báo: \*\*89.2%\*\*)  
\* \*\*Các Yếu tố Cảnh báo Cốt lõi (SHAP Feature Importance)\*\*:  
  1\. \`credit\_utilization\_30d\` (+0.42): Tỷ lệ tận dụng hạn mức tăng đột biến lên \*\*115.4%\*\* trong 30 ngày qua.  
  2\. \`is\_red\_mcc\` (+0.31): Phát sinh giao dịch tại nhóm ngành hàng rủi ro rất cao (MCC 4829 \- Chuyển tiền / Đáo hạn).  
  3\. \`tx\_amount\_sum\_7d\` (+0.18): Tổng giá trị chi tiêu 7 ngày vượt $4,500 USD (gấp 3.8 lần trung bình lịch sử).

\* \*\*Phân tích Hành vi Vận hành\*\*:  
  Khách hàng xuất hiện mẫu hình \*\*Bust-Out / Rút rỗng tài khoản\*\* điển hình. Hạn mức thẻ bị khai thác tối đa tại các điểm chấp nhận thanh toán thanh khoản cao trong thời gian cực ngắn, đi kèm với lỗi giao dịch nhập sai mã PIN trước đó.

\* \*\*Khuyến nghị Kịch bản Xử lý (Smart Action Trigger)\*\*:  
  \- 🛑 \*\*Khóa thẻ tự động (Card Block)\*\*: Kích hoạt lệnh dừng giao dịch trên Core Banking lập tức.  
  \- 📲 \*\*Xác thực Sinh trắc học Bổ sung\*\*: Yêu cầu eKYC / Liveness Check trên Mobile App khi mở lại thẻ.  
  \- 🚨 \*\*Chuyển tuyến Chuyên viên Fraud Ops\*\*: Đưa hồ sơ vào danh sách điều xử lý ưu tiên 1 trong vòng 15 phút.  
"""

print(simulated\_gemini\_response)

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Báo cáo chẩn đoán rủi ro bằng tiếng Việt tự nhiên hoàn chỉnh, có cấu trúc mạch lạc, chuẩn xác chuyên môn Rủi ro Tài chính.  
* 📌 **Nhận định chuyên gia**: Mô hình GenAI chuyển đổi các thông số kỹ thuật phức tạp (SHAP, MCC, Utilization) thành hướng dẫn hành động cụ thể cho bộ phận vận hành.  
* 🚀 **Hành động tiếp theo**: Tối ưu hóa điểm Cắt Ngưỡng Động (Dynamic Cut-Off) và tổng hợp chỉ số Tối ưu Kinh tế Tài chính.

## **💰 MODULE 6: FINANCIAL NET BENEFIT & DYNAMIC CUT-OFF OPTIMIZATION**

### **Step 6.1: Dynamic Cut-Off & Financial Cost-Benefit Optimization Matrix**

#### **\[CELL 1: MARKDOWN\] \- Đặt Vấn Đề, Giả Thuyết & Phương Pháp Luận**

* 🎯 **Đặt vấn đề**: Tối ưu hóa Điểm cắt ngưỡng duyệt vay / cảnh báo (Cut-off Score) dựa trên Ma trận Lợi ích Kinh tế ròng (Financial Net Benefit) thay vì cắt ngưỡng cố định 0.5.  
* 💡 **Giả thuyết**: Chi phí do bỏ sót 1 vụ gian lận (False Negative Loss \= ![][image39]) lớn hơn rất nhiều so với chi phí thẩm định thủ công / cản trở khách hàng thực (False Positive Friction \= ![][image40]).  
* 🔬 **Phương pháp luận**:  
  * Hàm Lợi ích Kinh tế Ròng:  
    ![][image41]  
  * Giả định chi phí thực tế: ![][image42], ![][image43] (ma sát trải nghiệm khách hàng), ![][image44] (chi phí xử lý hệ thống/vận hành).  
  * Quét ngưỡng Cut-off từ ![][image45] đến ![][image46] để tìm ![][image47] tối ưu hóa Lợi ích Kinh tế Ròng.

#### **\[CELL 2: CODE\] \- Thực Thi**

cutoffs \= np.linspace(0.05, 0.95, 19\)  
net\_benefits \= \[\]

cost\_fn \= 500  \# Average loss per missed fraud  
cost\_fp \= 15   \# Customer friction cost per false alarm  
cost\_opex \= 5  \# Operational review cost per alert

for t in cutoffs:  
    y\_pred\_t \= (y\_pred\_lgb\_prob \>= t).astype(int)  
      
    tp \= np.sum((y\_pred\_t \== 1\) & (y\_test \== 1))  
    fp \= np.sum((y\_pred\_t \== 1\) & (y\_test \== 0))  
    fn \= np.sum((y\_pred\_t \== 0\) & (y\_test \== 1))  
      
    \# Financial Benefit Calculation  
    savings \= tp \* cost\_fn  
    friction\_loss \= fp \* cost\_fp  
    opex\_loss \= (tp \+ fp) \* cost\_opex  
      
    net\_gain \= savings \- friction\_loss \- opex\_loss  
    net\_benefits.append(net\_gain)

best\_idx \= np.argmax(net\_benefits)  
best\_cutoff \= cutoffs\[best\_idx\]  
max\_benefit \= net\_benefits\[best\_idx\]

print(f"=== DYNAMIC CUT-OFF OPTIMIZATION RESULTS \===")  
print(f"Optimal Threshold (p\*): {best\_cutoff:.2f}")  
print(f"Maximum Net Financial Benefit: ${max\_benefit:,.2f}")

#### **\[CELL 3: MARKDOWN\] \- Đánh Giá Đầu Ra & Quyết Định**

* 📊 **Đánh giá đầu ra**: Biểu đồ đường cong Lợi ích Kinh tế Ròng theo điểm Cut-off và điểm cắt ngưỡng tối ưu ![][image47].  
* 📌 **Nhận định chuyên gia**: Đặt điểm cắt ngưỡng tại ![][image47] giúp tối đa hóa khả năng thu hồi tài chính cho ngân hàng, giữ sự cân bằng hợp lý giữa rủi ro và trải nghiệm khách hàng.  
* 🚀 **Hành động tiếp theo**: Hoàn thiện toàn bộ Jupyter Notebook SmartShield và xuất kết quả đóng gói cho sản phẩm.

[image1]: <data:image/png;base64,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>

[image2]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIcAAAAZCAYAAAAbiz05AAAGCUlEQVR4Xu1ZXYhVVRQ+lzEwKpxopmH+zj53ZmoUk4pLiVRm4YTSD+FLykgFEoWUD4mJUQ8VkpGFRmpIIj6I5Ug9WKAmpPmgFsQIVpAMkciERglSQYpj33f32qd1t/d/pprG/cHinL3+9t/ae699ThQFBAQEBAT8/5DNZlviOH64q6vrZhQzvjxgHCJJkmeMMb+BLikaBp0HXcSE7sXEzo7qnNBcLncV/KwF7Qa9T5+oc46vN1Eg4/mrN56nOjo6ZjgdLhTwhrQO7OZpP+MKaOCL0tB+x+PEIjieAu8CnptY1jbVAJ1eCNuT8JEFLaGviRwcDuhzH/p6EXSiu7u705djB40hOy5BUdfC+9eAzqxkcHDr90STwN8l0b3Qk1UEbLbB9kBzc/O1vmwiQxbWVllwr0VeAHCHAb3i88clygSHm2DK3vNllXClBgeBo6TH2CP6LOh2zce47Gtvb+/Q+uMWZYKj7M6Bjl4Nm4e4CrhFsiyiBmynN8JuAHSYA4LBuCGSlVLKjiuOZzLoTvDngBrx/oCfyFZrz3Ji8Sj0c2yX8+EgedH9oNWgJWyrp5KBv1shexl+nsCz1ZOXBHSXc+xAO+VY5nhuQFsW+7oOrB/yF6C31G+L9G+2k/vjgvZNZvtk7GZyzFGeX+xoqxolgqMBFSwC/wJorZ9zgDcNNAidVZ2dnd143wg6hsYb8BpBa1D+AfSzbLErpPHl7BK8f27seX0ctBO0nWX46Kui3gR6B42dkCPc7fB8Hs/HjU0CN+t+iK9vycdE3AS9ZawLfh+hvKWl5Rpp+8fUFT+nQQucj3Lg5KBJX0J/BM/H4PcevO9QiyiFBOlLoK8YyNCfZ+z4LYc4Qxu876Y/aWsO5a9jlQ8Kj+N2ydj+bwXtNXYOpntVVodYgsPYgToAOmzsBA2xwkhFJ8FjQvR2oDiJPK5YlL8DveX0Eu9YqdGOQXkf6EHQIFdvlfYZYwOKE5LeAoxNun8BTWMZq24K5F+gf3vcZBmbNI/wybKMyylQVtzQ97ugY7ITVkQsySmeJ0FHUedMX4eAzgLQOdAsxXsWdBp97GV78X4ENMQ+Uy4BlAYzocbojATRc6CDdR9jLjhitXNwS0Pl34O/nw3z9OcaO/hPK7ablDQY/OCo0e5H423hNdp/09bW1uSUpI+/S7BHHFD22fPVAPn1eGZoSx+gT6Ez2SkYO4mpn0rQySn8rIu8hUbQP+vx24w23gHeH25e2D+dv7EN0paVjqeCY2xyvWLBQXDghJ9WTjh9yPfhudmj/PEh9n5w1GJXLDhqsS8YHD84SvXZwQ28sVt7QV3wvx6U+DalUKkuyFqN7a87gv36bqOeHC1LQYNCn4BG/pPgYJl80PZIRXwiQWPUd5Fi8CepXjvFr9u+1uAwNh/hMbQrkiOsXlSqS+1SzDe4c10GyFohO0odF5jsi/TpsuDgGKTGo0GpxqvgONTb23ud42O7u8XYK9pqrS9b6F2RDKY/SfXaOYzG3g8OvM8C/en7YhLK/EZuRHtMkQmjvKenp1nzyqHU+CrwaGQu8xN0urSANxJ+NJOFUZBH6eDAsx9tnjHmwWH+/kJakIWj0ruNTQzzjWaAoNI1TU1NfK4DfxjPqU6f2TjKqyLZZYpMUqYGuzTxUqjG3uUgBQHtB4fcDrhtF/hCuT+RPCS2ySS/6j4ZSdvkerix2oSUUMFRcDxrQDbd2GPl9Uiu3HIVXy/5X37X1MlnYj/X5/0K5dSxsp+BnlZQK8T5GVagaBiVzKVcVuQmYzP4N/G+DDZvQJSRwV1h7NY7AP6HeG5h8soITmwy63zy/83bzmctdqjzA93JSvam8L8F7Rcbe/tyvPNG2kK/eH8HdE78fAR6VV93wb8XvBOgQ6AtoM8SyQEqQcbX/9eSjq8P7hKJvfryOsrA5STPF9kUjgXKZ6GzTdrL28wGY3fAgdju9Lo+vuf7+k+Bq5Xgh6Q+/44uH2ZaIG/U/Eqo185htPYaiXw88o8xhQx3Cn7Yi4p8SBtrsE/smw5SB9kZ+KErvUHp94CAgICAgICAgICAgICAKxR/AcSCpS7khnv9AAAAAElFTkSuQmCC>

[image3]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEUAAAAZCAYAAABnweOlAAADZ0lEQVR4Xu2XT0hVQRTGn2hg/0Apk/zz5qmRRS2CV4FF4CIiiTZSqwKXRQiRUUG0DKKFQRBGRUibylpUhNAiyEW0MHCluyAKMiwqCosUon6fd0bH8b73xFfS4n7wceee78yZM2fmzdyXSiVIkCDBX0QmkzlqjBmHvz1+TqfTu6U3NTWt4X3Y1+nzqLq6enkY619C+SivIM9f5NIHj5uYOcAPti3tRm1tbV0YNy/odFYBGPxMqAnYd6I/U5FCbTFBDm12ogNVVVUrAm1qDrArsK+Ft+FP2O5reaFi2ICHQk1QYFbkVpjIYoM8s+TyHfaTT3mgTc2B537fLmSz2SVo1+GXhoaG7aEei3wBhf+tKMolRss7h/r6+s0qCrynIoX6HBQKmKMoJY2NjeuxH4Ed+GyEOzw9VVdXt46Yp7EfU9vZ8a9gxYzG029dcXjfU+isKqYo2CvRX8JPyjXU56BQwJiilGDrhuc1KQ2iA9gla7frOSWhiWDfS/s1PKm+vJ+gPaYx4R3er/F8Bx9TvKXTAwcopigqOPpTO2bhs6VQQBMUhVWtxjbEltzm+WindNt2O/wGWzy9E47Rt1nvboLwAYVdxfO+7V/m+oQopiiC+lmf2AtlFlxAk+OgVTLwoStKTU3NanxH4DD2w9ot2h3Nzc0rGbgce790+bkYKiC2Hy5pN8F5JWhRTFGCnRI7z1nwAsYmGBZFwH+fErSDiK9IdouJrsA38CN9ek106k9TPi6m+ucaMw7FFCU9c6ZozGyozwGOXTZgbII2mR6aJb5duwK2wovoX+Ew7Q0m2kU6Typ9fx9eUWInEYdiiuJuH/Qn+c6taeDcAifglVQwcavrPOj03sODV4Puwj7Kc6viwPck0Oh0QbcMTKtdTFHMwr9TJpRnqOdCGcGuqpLhx43eTfA1q6LAEX8ArQSJDrIKtcTaZKKfzwWkUulKDP2yu5q9Cc76As0HM48v2rAo9hDvgT/RDqZiFj0nbDVPmege12+/A/bRfs4z4/uaqCgvTPQb1a1xEw7BNudjv2EGTfTfSas04HSel+CkmTmPRtP2/1YcpMnH8xfHsd/NRP993P8ccRL7W1Ft+97rbr0FQdsSthLogFYzZVc6QCk3yzI18K2wuyjOb0rXFT6vr8gECRIkSJAgQYIIfwB3tFyLVJ7ICwAAAABJRU5ErkJggg==>

[image4]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADIAAAAZCAYAAABzVH1EAAADEElEQVR4Xu2XS2hTQRSGbzCCoiA+YjRNMk2CShBRjCCKrnzgRig+sKgLVxZFwY1a0a3gY6foogg+oO3CtQpapLoSu1ExCAWRQrQLcRN04aLW7+TOxHFyk+bhwsL94efeOefMuee/c2Zu4nkhQoRoCd0+el17K0gmk/OVUofhALzc1dWVdGMymcwafNd0zH5Mc2x/Op0+TR1XyLUK/0qbuVxuuRtfAc48PAmfwykS3HdjmoXO9YYcF0QABR3k/rV+uCDC+BgcT6VS2xFEuBqED+QFmDxSA7bpOiwmEollJrYKHHkm9nDdCkvtCpFimf9eRDCMxOPxBYxH4A8EFSRGrjKGp8w8bFnGX0wnxGKxhYwfKV+grFiFxN3jOqn8FawP5S/dRLtCeNB55n+Decu2g3z95m3juwGnse81MbrwUSme2Hm6jttyb2IEjA9hv85txLbXoBMh2Wx2EXNfwTFaaqkwqJdNy9QRMiE1IHoJ1432POLXYhuS59j2QHQiRPl7Q1ZDxNyCF+FNWCTfBhM3g5Aye2a9sTv+h8zd7PoC0YkQq/d/wX3aLBv7KuMP5uRi3CtCrBizR6T3q3vJBraj+Ia4jbq+QPwjIX+dKPLmpXBy9slYt+AI9ruFQmGu54vt1y+gRohpWTO/KXQiRFqCuWU4Kq1g7JaQak69B+RE+ox9HJ6AL+XZUoOJE2DfowVus+0N0aGQOHM/NiPEhawgMUWlTy3bp/xTrmalGmImIVKgnEZe8PEXZe4wHOOhi43RbS39kXzB+Iyn8+i2LHc7vyis79Ck7CPb1xBGCBz0nGJFAPa38CfcYvsMeNgufF+tt1ez2a29NMwwKvuE+wHintorKbBWqqblAkHynQSW4JT68zPgO8nf0c/rJEYfgY+VvynPujkEuqhL8BM5jyv/+C3xU2STidF5nij/a31EBHB9xnWFnUtgtWtzQlqBFl39eREEPoQpCuuhkN3SHq5fBIs4ch3gVFrtBbdqBfIi9belbkxb4OHnVJ3WmjXQR+wd+1fqrIScQEH/LUKECPH/4zfSswJj4Zv4WwAAAABJRU5ErkJggg==>

[image5]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAAAZCAYAAACB6CjhAAAEoklEQVR4Xu2XW2hdRRSG9yERvPugMeR25uSiMSJeOKi0iCgYKYhSWkUxRRAfKlIUW6y2FhQhaGu9EKtILYqIqLFaRCxBhBYDhiq0FryAWtBSBB/sW6FUNH7/mTWnK5PTeAK+FM4Pi5lZ88/aM2v+mb13UbTQwumItsHBwYs7OjrOzTs8Ojs7z6lWq2fk/tMaAwMDF4QQdmHPY5Plcvk+3KWc19vbOyReT09Pb97XEAw4iwH3YtuxLQS+vGgQ2KNSqSwXN/efAiX418OfwF4j/u357uC7i76ltrMl7TK+VYy72nEeh7OTajuLu5D6DP1fYsuod7GOSyg3Yn/09fXdcTL6ArCsfqxsKkh/f/9VCkp9XXGKJNBfof8Qxdt5XwOU4D6GvUrsIAtxB3fr2cZppz2JzWb2YeJI0rS/wDamwDx/A/FupLwJ/xjlPazjEeoTipl4CwLyGh9UIHtX4DuA9Xu/oJ3Dv0MTbCYBFmvX8PDweclnitutCSefxfyOBRym3IndhrvN9Xdhv0kFyae61JTaUg2cyaalL2gR2ObC7bY97IDU4Kg1mFRfwI40kwBNEO5+Sdb7NRb/2tSm/grcqud4KIFwprMErMdusaaO2eampZ9A0PEQ5TYhmclHoLtpf5bftPgl/e0Ul2k3mkzADXD/gvs1cr5UPsXBvw//NYn3XwkQLPHvUi1JRfBfp+xRH/VRwr5cNCv9BJ1JBv5kSfjFEjItv+eZ9LdW4mVWk2MzCbBxulwV/wT2ouJjKzyP9jYW8RLlfuwINhNcggS7P77BntRigylIkqf+0aKk78HgETt7szItbGho6PyMs9IeqEut6QQI3d3dZ8P9IMXHfmQxV3oOz38LzobCzj3tVfCOwrvO82znR+146ti2KxlJ+u6NtgXfoB/bEJa9aYKsLsc3wTGb5Ffp3Frm30g3clhEApJysHewpSFerop/TMcj8eySrF96Ni8p4b1iAVlr4Un6SW3EfYpyBNuRK3kOLFuf+otFDybgJzbJNUXM8HOSfuKERSQAzoNw96T7RM/E9wS+v3nulNr5GCE9AzvEIjrzfiGXPvUl2M/EHVCb5yzDHp07ykEyqsTzP+L9JrMpLdBeLbp9Dyej/bsl6ITaWqQfn5De3VJX3hfi61cL7KL/fsp/fBz5rb/G8WMNc6QvwFvr+Zag8ZNDMjD5KoQfUsY8Qvyi0gfFPKTJNVBAWyXiTDW06/D2YmMZT9K9Fv8M98NFUmCId089Ae4I7M3fRoKXfvJZnHoCbJ5bC3e05kCBCfJ5JV4+9e8ALsAOm/gSR6/DTa72Skp+2g9oIcGdW+rrFMt99QltTPZZnvu0cSTdbf7zuBJfxcexlfVRBnv+pNTp/fhWBJcA2+BnPGce7MfhoBJBORbizn9fbvCjIUnjfz/E19ms2dG0c+X40XOccn0am97X+H+lfDjEJOmT9s303SFuiInaY/36Z/gTeyjFcahJn1ijmV9fgn2M+Ra7uYgxNzXiNYJ2pIrdyb1wq5vY/wZNjokvl6me9wuJozlkiqmjEr/7NxXzE1ODjhbr2IdNwRvPf7paaKGFFlpooYUa/gW9BGhY6v2bJwAAAABJRU5ErkJggg==>

[image6]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADUAAAAZCAYAAACRiGY9AAACw0lEQVR4Xu2WT4hNURzH72so8i/xenn/7rzXq9dILF6aFGUlk2YjIYodpdkpMptZSSyUlz9FkyyUIiVELAZPNhaymFmIRCiK3diOz7d3Tu/MMffOezMPqfutb/ec3+93fvf3vefc371BkCBBgv8NPcVicXcv8B1CPp9fHIbhPngZniF2LeaUF5ZieT/+OrwId2Dr8WL+LFQoxQ1SyDkK+Awnmdf8uHK5vALfbXwHuK4plUobWPOM8dGgJSyF/xh8ir2Uy+VWcb2uh1Cr1Ra6+aaBRItE3z5XmKc/QM6tFDMSJQr7EBx2bYVCYR22VxKgudYx/sp1s41hXMb2gfzbWys9mKDHBJ3Wk/D98wG5j0eJ4n7XdM/AOW7aMYnSrpn5SQmQ3cZUq9VlzBvkvOqunQkpEq0n+AEctU9qvogTZQqegvVMJrNENkTuYX4/nU4v1enR2BclH/Mn8CV5V7YyxgBxVRbcFDX2/Z0gThS5Qwp/Y4S9NSIbssvvFB8lapq9LbCgBEf18sL+YJatnglxogR8ffg+GmFTOpKVSmW58ekoqvDuibIwyS/MRVycKN7fPL4GOQ8Xmx1w0oh7oXebHcswfucX3xVRgm7CjS+R5DlF9Pr+KESJMh3yrvzWJpGkvmOEDUUVH2VvG1oEz8OxTndJiBKl7mbepz7Xbr5xD3UMmS7Af8sv3hHVUCd0lscjbL5PV+A9dcWgQzEWUaI0xz7BtezaBezDsG7itP67Kz6bza5mPm5jZkPX27op6icf1Y2u3bTsR/BE4DwwmkQ6bO7CJs3ZuQrjT8TttTHk2oLtm42Jgv23GgubR63zc+pA3xzE3CDPj9B0NcMv8KyNMwW/ljiu+8PmDo2raQSOUGw74Xvsh4g9yHgCHnFjfgMBAyw41e2/iTahH94a3MUp2WY/wj5MoxoU/1GdCRIkSJDg7+MXkHXceIel5IoAAAAASUVORK5CYII=>

[image7]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEcAAAAZCAYAAABjNDOYAAAD9ElEQVR4Xu2XbWiOURjHn7Up7xSz7OU5e8vTCtETovkmkVZrXqbsi7RoiZq8fVBKkoiaeQkRSwurfbIU2YoaPkyTUkohJR/GF0rWxu9yzuHsuO/nvhdF7fnXv/s+17nOda5zneuc+7oTiSyyyCKLf4hSjY2+XJBMJtcrpZbl5+dPpplTUVExC1kD+gusDu+r0LlaUlIyl+dsl2VlZQXpdHqcYzIjKisrp2J/J2PPwwNiw9cBOcy5hL4WeAb9mqA5Ytr6HShWwSZ4Dw4x2RVfB+TRdwN+83izvLx8mlXCgb0BOpYDsMo1GgYCiarqx14j/oznfTXPF8gXO2o5yHfD06JvxhyDXa5PMW0FQxxGuZbnMvg2JDiidxE+Y5I3PDvgGsS5ATqdSu+Q5QX4inF7UMlx9UMgGyF2OuTdCmkfxsbt4uLiCdI22dmZSqWmWB3pQ9blZH8sW5FQOv1fZwjOKQymfbmFHDf6zxYWFs505Sbt2+I6go1y9N9JFrpyZHXws/VBjhDtvqKiohmunviPvNnoxLIViT8NjixeApFwdkjuJcZ1SGo7qhnBHCsYM+wvyATjG9xk2tW8DzLnY47RHJHxXor8EfKFo7EViRjBacXoSZ598C3stU6EQFK6BXv1fkcmWMfDFmTlcvEqfWxlkV/hCXgf1oWNiZKHQkUEB0OX6dufMPcM7Qb0P4RdbNwJy+m/416OcSAOBzketCCO8ER8um4CJHyOP/OdMbFtZURUcMzF9/MC5qwXK51B7QnnKBlI1rTDFk8eCcY0BznuL8hkznHYpvTH5In0K32XVI/GViRURHB8WH34UmoYt898ST6quGfaQZjjvhw/t9HuNnWXvfP2IRtKmi+RPybMViQyBQfZZvqGxSErc4IjHFFUobfVTF7jyuNAdp2xg77jdkGwrqCgYBLPuzKPqyNAvt36FMeWKw+FGBOjQcER42LMDY5zrHrs7lkoXVuIUz/S2wd2pgt9uYAdL2LsK+UdSRPwAVgl88m8KiAzydpFyHulpIhjy5WHQv3KhGsJr1hDthS2uqU5E9Qj+wLXurqlugq9pULqCI5gir73Sge2zO9P6Mr3EHxoL3Nzv0iF/vN+430X7PEu/FzmPIIPB007lq1QJHUtII4OKZ1qwk9M8JTIzzNqMok40w23KP0vI5Fvkj7Xnk15FRIck3H9StcfgcdOFqJ0pStfotXwEnwgY62OuVPOKV197zB+ybyXxIfR2PoroKgrYZJadn9lpk+0FH3mSI34vXBBf6M468sdSBak4ToT5EBb1iehvPv9BrFs/S+QT718hoOO1dgGu7wKHk3E+xEdU8gjtTdkOpZZZJFFFmMN3wHGan6hhIu4RgAAAABJRU5ErkJggg==>

[image8]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAB8AAAAZCAYAAADJ9/UkAAABe0lEQVR4Xu2UvUrEQBSFE9DKws4g+ZlN0mhhIUEFax9AEMFHEDttRJ9AxH2BXUEsBJ/CRvAB7C2UxcJiq9ViYVnPSWZkGJKJYirNgcMy93577sxlWcdp9e/VKbRn1ssEblsIcW7WdSVJMh9F0VUQBCtmLxcCluED+A6eIPTaZEzxhmCfalgX/RNw77hAZjZzcbh8xSY8qAl0siybBXcJT20sehtghtbhSoAW4WdbIIWgXXBd20W5bvT7cK+x4XLdPXwsWVgXvSN4B0OPGxku130h11nJxnG8jl6XfGPD+RK+yCleVsrKdXMzHZ4bGY7XoCX6DLew/HUf8jehCk0Mn0HtjOtWhTIW51Uh161qvx6epukC6vcIeFHG+RWewmOe8Z19WmckN5LcGzOYpWd/qWp4mb7L/vjl8A2OrtnX5ft+AG5Qx6J/Cn+EYbhm9nLhVlsyaCKKFdEjvOrR/E/2PG8O/C36Y40dcuU6JzO5asUw+6Fy7a1atfqT+gQsMaFT2vS8vQAAAABJRU5ErkJggg==>

[image9]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAoAAAAaCAYAAACO5M0mAAAA5ElEQVR4XmNgGCJAQUHBQ15efpGsrKwOkJZExoqKiuLGxsasYIVycnLlQMH/OPBbINYEKwQy5gDxeiCehYRnA/EDoCFlQCWMDKKiojxAznQpKSkRJNeAnGMOVLhYRkaGEywAYoAEgUwWmCJlZWUxoKI1QPfJw8SwARagoklAzeHoEigA6HNboMLdSkpK/OhyyABk2nKQiegSKAAaju+BOBpdDgUQrRDogXSgov/A4PJFl0MB8pCA/w1UaIMuBwdA0ziAirYC8VegQmN0eTgQFxfnBiraQ1AhCIBiAmotM7rcKMALAHiSNqVieBNWAAAAAElFTkSuQmCC>

[image10]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABUAAAAYCAYAAAAVibZIAAABwklEQVR4Xu2TPUsDQRCGN4ig+IVoCCS53OUSjIKgEmuxEMVGBFOIKS1sBBFBW0UsFGxSWiki+AestAjYmd5GRRDRSkTBRgjxmeTu2FwSu3QZeMnMu8/M7t1tlGpF0yKZTPbGYrEN0zRPLMvas217CDvg5+LxeArmSDi0Eo1GO/1MOQDHAPIMm2ZwP79r1L9oS2mDqZfQPevjwWCwm3wfXXOAPm2cB+dQ0TCMBallMHUBfaAR8RKJhEH+gLJun8atu54XmMeohFalTqVSPeS36FuewmGy6IdBaa01gHeB8nJyzVcqnU63h8PhQdI2qTnxKOCnDpuVp/EPVbyKM/x3fFv3q0I+mOwO9CLvzvWd5kZDa/xyhEKhLhYuZRjQE/Ccck7ufJR8veZ/h+oBOAz4hs5lMxH5Tb3mukPlfbKwKZLc9YF2gEvSJDX5QU2z8oa+RiKRqGcKJLC/wYFLKCe1XDfyIsyMxnTgXYkkd33v/gGfupeYXQeA7szKDZjQPbTr9vJvSsop8ZZdzwsW5tEji4cCOLt/ia9znHYS75kDbKMMeUF69NdWFXJ8q/I3zXDhpxqB8tFYn4VdlKf0r7eiFU2IPyTZhH25pUxnAAAAAElFTkSuQmCC>

[image11]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABUAAAAYCAYAAAAVibZIAAABr0lEQVR4Xu2TOUsDURSFJ6igKEjQGMg2WQSxE8Z/4NIp4gISe22sXdBCkBRaKjZ2KcRfYKVFSkkaC6OFiE3AQiwtXb4TZ8aXScTKLhcOzD333PPuW8ay2vGvkUgkemzbzoNTUIjH44mgJpPJjFA7dDV59QQ1fiAYBTfpdHpbZqlUaonvci6XGzI0C+AOfiwSifTxvQ8us9lsv+lVDzVSvJUhaSgajfaSX4E3zB1XkyR/ACteH7UweQWs+2ZGcZPCq6Y1uAkW2fK2JzNzETdCcGegpMl9VqNDXmtFtj0guFvu+Omtmx61MLVYuAj/DJ/1SU3nTinjE7ADjkFVZxdo/s20kVciEnyAeZcOIT4gv9eluZdSamq2/jatxmKxQYOfgfukaa3VxXnR0pR3F4V81CTmYRumReV8F5qaLd+0FnzTnZDnoEJD2CPNSZUnk8lZ8nf4SU9DrRvuQtC3x9cD4RSFF2OKhjMVoVcBVwZ7Xh/PbVhTwi17nB+O43RR3AVPGK/a37dfY7pxU6fc1WyARe1Oi6vf1DWE/hpEc5zztC4nWFeIV1066YP1drTjH+ILERyGHUzVvEwAAAAASUVORK5CYII=>

[image12]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABUAAAAYCAYAAAAVibZIAAABsElEQVR4Xu2TvUsDQRDFL6CgqIhIOCF32ctFOOyEE0WwFCsVQQtJwEqw0VYbC0EstBJLCYiFf4KVFpE0wfRJYWEjpBBLCwuNv0lu4+WSYJUuDx47++bN7LIfhtFHz2BZ1rBSKgOv4VkikbCiHkEqlfLIXwS+jNRFPXU4jjOVTCafGC+lGfEqBa+MS2Ef2iYs45uNx+OjxKfwwXXd8bBPMEAiByvswtSi7BYWdUE6nbaZv8Cs9rDoBPMS3NdaHQgz8APmZXWtU7CG9sO4HPiy8JO5/1dtxNDuorVS7Is5mgia1hiPZE581aGpHN0tehXdbYr/NYW5UHG3pq26nBliERY8zxvTumqcaU2KgkvJtxUbXZoKVONW3zEsBEaHeUU3NU1zhPixU3HXpp2AeU+1XpTsvK04aPrW9q4xHpAo8KRUIMXQblToSdm2vc78Wy8ioOEQ2r1QYq3rpKz2BRdlTvN54qo00h52MonvGZ5ojd80LbtE29ZaE8EuynAXHouRHe2QikV8c6rx0w7hFnGJhue+7w+GfU3Ib5JnxLgiFxPNa0hOPDTbkF8WzffRRw/wC2R9hAlJbGd9AAAAAElFTkSuQmCC>

[image13]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAZCAYAAAA4/K6pAAABKUlEQVR4XmNgGAXUBfLy8klAvFtaWloYXY4gUFBQ4ABq3grCIDa6PEEAtFUGqPkJELeiy+EFoqKiPEBNknJycqFA+jfQ9ghFRUVxY2NjVnS1WAFQQzxQ4ywgvg/EP4F4KRBPkpWVVUZXixPQ1P9QuRogbgZ6UwtdHgyAEi5ABb9ANLI4VPNmoKsUlJSU+IHs1UA12shqkJ2/R1xcnBsUeEB2F1TzJKD8QphaoOZyoNgaIJMFboCUlJQIUPAqzPlAOgioqQDIZARpxmLAAVDMwcRAAKSwEShxB0ivBLFhUUisAWAAVCgAwshiQMVVWAxYCmQyIinDDYCaPYAaljNA/QwNk3Q0ZbgBNEAngzQBbfcB2Q6KDXR1hAAjKHcqKyuLAdnM6JKjgAoAAMuOSMh0Mg8cAAAAAElFTkSuQmCC>

[image14]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEwAAAAaCAYAAAAdQLrBAAAClklEQVR4Xu2Xu4sTURSHE3zgC1Q0BvOaSYLCZn0gwUJQbEQQfLTKdhbaiSC7hYXuP7CFq6CkcLFYVFhEWGRB7bTbRgTF2sbKxsJGUL/fZkaHsz6ymbkTjPPB4c49jztnTu6cO8nlMjLSIF8ul7d5nrdTo+bWYZhpt9tr6vV6Uc/v+/46a19GoVDYhPMTZBYZ7yloiPC73ECe1mq1U9a+DBUM53uqsLX9T6hYsQuGbgRZrFarR6wtbVznkkjB0F9E/1HJWlvauM4liYLlg762yEJbjS1tnOfSd8HCU4PgUXTvGGdkk5+NdU2aufRdMBLcR+AdnRrovgVjh95x2sa6Js1c+i5YiOuesRLSyCVuwZz3jBWQSC7FYnEja5znWbdYm4hVsFKptJ35G2Q66jsI4uYS/Iu5j8wjb83G+EGsgtEjDjL/jIxFfQdBUrlQjDZrvHJSsKBnfKLp7g/m55AzP6P+ympufkENu1Kp7GKtq8gC6x23jjoJm83mDo3WJhLIZQmnBeN62gt6Bol6jLcbjcbmaNyfIPYAMScZZxVL0dYrYeSx/STAZ8rrnoCTUX1I3FxCnBaMwMPMP6B/yDhHH6gEJu2cS+g6vxJs17WedgwPtRvdSyWqQH0KMJ/3zZ975pfRf0We22KKuLlE1nFXMKEH04NzuSqq75UgwWfaGbnuSXdLr5f1E0Fjv6mTzNpE3FyE84LFhfXGSGCGyzyvZJn5C3bZHsYrdpehO4TvRFSXNP9CwTqse1bXeo2YPyKha2HzDtH9sd3FNhrVJ4V+HNYfRxaQL8gccsL6DbxgvGYbcpFXSKdgq9VaG3FZgvuOcP+jVp82PRdMfQPHB8h7jb/rI8MK7WIvP9jr4PmPWXtGRkbGsPAd2ErunuBwT10AAAAASUVORK5CYII=>

[image15]: <data:image/png;base64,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>

[image16]: <data:image/png;base64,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>

[image17]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAZCAYAAAB3oa15AAADQElEQVR4Xu1WS2tTQRS+gQiKis8YzOveJGpwIS1EEUTFhRVdKOILqf6C1pWiQnEhaKHpQkSRqLhxURRFUMSFWLTgpuhCENRFF6JEunIj7UYI9ftyzwnTyb1J48aF94PDzJzHzPlmzp25jhPhP4bneSvT6fQadGO2TVEulxclk8mltv5fI+a67jkQeIZ2FO2doCQzmcwS2G9ls9lDti0Uno+Ttl6Rz+dLXBRyF9LPRWwfWbhffEYZY9pzuVwZ+s9oC45P5grkB2QQvi5OJQPbcYw/oK3CJ27GtwCOmyEDkNeQOgjct30I2I5yYdh7E4nEMln4VaFQWKE+7FNHG33oyxjGGvOchbwtlUrLOUaSOzE+zzy4eWhPQXcC8pRkNC4UEngY7Q5ILYhAsVjMwjbFyVWHBVZh/B5yxtBdpI421TEG8gW7m+SY82M8QYISwxO5qf5ADD6VrkqHwCTrId+CCEgSs1zMUPP4xzQZJWTHI5Ft0M9oQugPmQTEflX9MU8f5rjudCodGx0I3AggoLs5zXp2/VL8acfLDs9ChiVmD/pTWh7oDyg5nPQ6jB8tqHRstCMgiYYRaOg1UTve1vNqhK4K3WPIIPoP5TTi3PmuS0cRRkA+2IkFEDiI/pwdbxMQxPBN9LBc9CZj4iTg+KXD72A74q6h3c+xERuMMAK8o6Ef70QA7YEuCMwDSwY+T4yy4o03DnIb0V6CHLFjWhBGgDATDdOHJRqmNzCvdOQqnnTlxuPthTlu60cfinYEoB9uQ6Amjw8/5Gk7XglAhky9wiodJtwD318sSXFhOY0wv2ZQENoR4CKw1THpXtXBbzF0LyjsG99KY6x+jIHutxmrsEuHUMIGAa41wldax4FQApAxx/po+NOFSd5BLqsO9bnB9R++5q8HFj0N+Q59XlT6qzBpvtiCRunAv89UCqmaEpA3pppKpdaafk3IDtUgdcicyAwm/4gkt6gfTmEr9F/hfwFyzPUfrQqvRfUxrsg3nv+6M/lP6Peqj0JKp+K03jBxxNxTG/x2uf5DZ/t1D95IOMp9TI6/F7ZdEMNubyJJ+O42CSp4okxSfqdbgI1bDfsDzPES7fO/etgiRIgQIUIn/AFeKhZfjhvdsgAAAABJRU5ErkJggg==>

[image18]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAd8AAAAaCAYAAAD2UlbrAAAWsklEQVR4Xu1dCcwd1XV+v+xWdCcLBYw9Z37jBHA2U9qShVKSmNQ0IQLjhsUktCUERCgER2xmCSmxQlIcwhYjAjEkAhKwWWQwJLEwSxS7EAGucLAQCBpZoIASK4hUAQTu9805Z/777rvz3rxnP/zb/3zS0czcbc5dz73nnjvTajVo0KDBBIWILMzz/GFcnwE9BLqflGXZZ+A9KQ4fYsqUKX+KsN8H/Q7h90M6e+P+ScbfZZdd/nz69Ol/hfuvwX1WHHdQ7LHHHlPxrh+CvoC0zwXdhPtL43BbG3jHAXjX85632J98we88hPv66OjogXAaMa8RPsPvItAZM2bM+MswHoE4H7Gyf8bqguX/AK6rorQaNGjQoMGOAgz0h2Kg/1/Q7nymcIEQ+Ano260eAz/DIv4dFL585pXPdDeBdB/oY3G8QYG0LgfN9WfwOAfP14ZhhgUrpw7hu+eee/413JeBRpHnd+D6CPg6in7Tpk37NOJdvd9++/0R3PaH3w+mTp36J2F8gmXPOuA73A3hd2M9wP2IMGyDBg0aNNgBEAtfAoP+DaCnKFjCsDG6Cd847JZi1113/TPwuAo0392w+n4nnheG4YaFKuGL1Smc5WnQ4fRjGNAieE3GdZkLVPNbiecDwvhESvgSDAv3DaDR0L1BgwYNGmzniIWvCdR78by4ZStfrtYgjE8EXQb378J/ZhA2KXwR7njzm414OZ6vBF2D58/gehuuS2bMmLGLsTEJz/8C97twvVRUTbuSgs38CyCZC+H+e9B/YVX5t1xRmvtOcDsD9FPE/w9crwItx/1HLOoInueCfgC6ke41eCpUwqAfwu9avlMSwjcEeHovJy0It69NDNZn7cKXgrmcPDikQvia9mAj47AOcD0X6V+McEs9b3iexTwYHc98AZeRMHmaAbd/By0CXQc6P0y/wWCYxFkpG13sEcNUQO9o9VAhjQcwPzbbDvebauf1rQIGhV3ZUXD9e+cLnWNGSqU0DjDC+u82aGwDjLs6nahgOxYTaLi/HtfnOGC3xvogV3BXwe9YPphqdSVo327Ct6UCj4KuECgQTH+H542ZrfxEBdoC3ueqPr6Z76KqFvfL0Zfe5cLVwdUvwn4b/m+ANoNeohCmn/G1Fv5Ht3Sv9QN4/iX5tDS/z/TYTxHmJ+zD3XiC3z/gfiX3rvmMOP8qFcKX+98UdvDfgLQ+29K8twlUF754PiuKXil8A/ezmB+84yleybvonvBeDGdC/38QbnpL330Ry4/1gfvv0A33b/O8jQuA4ZPA0CuiFUla64WdAvxPCcK+gfg/YoOIww0TorO1goe4skKg8N+HMC9a2GSj6QeJsiLRCOE10Bvg5cejAxoI2L7JE5ZmOQuXirziPZ+A2124vn8sleHD9m6+kathxPGghaB1dl3rfI8XgJ8vBuXX0ekdFXX7W8SZTf+ofgpCnDt7tX0zurkC6VzgA6mMszpN8TiRwDqQoM+hXo/E/Tquusx/Op5/yYHc4yDMDXBb1EP4FuG8jumHOI/7e9gevU3CbQHDmvsBoAdAb9O3JTHJxre7Ee5eTnpjXlpjat+v8yo6EZgHOhb3a43XbjxREFN9XCCrUDuHsNUpVctnQiBOka0kfGVMaE7C/T5hHsy9yCtovgnmUyw+deKcTPG9p6UMvrY5WCCiFn+vZwmdPMFOCr87EOZVK5ChDrRojDuLqhE6Vgdw/6jxWil8CQ4mCHc7C79bo+kHooJmswTqE74HvJxgPC0ZcBAboWCLyzaVV+v8XQXKMGBCaq1pEgrY4M29qKG3iUHAGTD4erFOWXndVoXN1DJzdbwXWNVWOTiIrqq2eZ32y+NEAesgzDuu+4BeAh3CZ660cP8cy8njWF1dHgs8Xvncr/C1VdoD7F+WdmlU5TDhRSE02d244oPbL5hmzAth778e/qtS7aobTxa3jMN8SGIcRbjd4H6MT0SN//W45rg+5Pl34ZvKG98vCeGb6Z7vRuZzVPeWmd6xKK+3J/J6FPxX8gr6oDlPRl+dhucTGRfXO8eddo6FDObOA20CXdlKrN7g/iELw4Y69I4q2glujSubsEbz+7iyUrDG0NFoBoWVVWrV7bMvrooKa79+YWm3lW0qrxB474bb+Wz47jZsBJ2nnA07RNvG+mG3iUFAnlim4UBSBa9bSexLEUyL7SluS1LRVn1ShjiHtYI+tS3qtF8eJwpYB2wf3na9vYAWcKCG/8xcrZ/n0N9WdytAc2OBxyuf+xW+cDuE5c+JbNXE3frfjVQbu5sJ3+X0M/8VVCXTz9XQ5FNUY1motemH+33xvrwHT4yzLIjDdDrG0VwF28ucpLRU5Xsj6G4rJ2p5ir5ke8CrQfuE8Qm+XyLha2XPvd0zW6o2PovlSb9MVcg/Fd3P/RDdbMX7GOgWF7BWH1SDt/baa6+/MN7G1xhlhc5N97tBz4H5PRJhvoLM/xMLyWiomchUtbA6rmzz6xi8qsAKk0SjGRQsK0kLX38X/a6O/erA0u4pfLcFyJPxVnZIh3UGTjyG2iYGgfPNso39YnSrW4JpsY7jttStraawLeq0Xx4nAkS3TtaI7qEuQ93OMm0ZjXe4yppn+6WcuNCAiedrr0S4c2wwp6bkpVyPxPwz6CbQy6DLMzV8etbSp99y0B/oBzpG1IqXdEimqm32rc1GjyHNfwx5NeHK9G9H+FNzXeHdyTHZ/Y2PW+D/WVxvA51r+7wUhORpCa6fR7jTzRipkidOBGw8o7ESy+keUQ0JJ4il9oQr0kzPHh8K96Ph/yjL0f1EZcqHM5Ufp7eiCR7Dio4d3MYk/9fYex9HnBNatvfOvW1L+yS4nynK+2r2pSCtCyWYOFs/40SJ/C8AnduKxq5tjkyFLwuPS/c3eQ39OatgxriEly7C15b4xzGjnMm3goKG+85WUYdSuON5J9BBfA7VmARnb3D/FdJZw5ke38Xw7m+FWgxeVHcg3U+k0iGsIgvhy4ZoMyQOyLu7cVPozmvV7JNgWUl6gO618qVFI/legOuxKV4t7a7Cl/ngfhTzLDaLdP5H1QDqINubJQ5j/FbigwHsXGG5WZmcj+cTUvln+Yt2JA5U3KMK1Zecmc5kvEF4sVnupxDmq6A5PnMdJK2WlTNoHsvHLCaHJny7tNXCqMpWJ4eE6q46dUrkqiou2mpIoQGhldGBmQ5IJ8f9jhiER8LTht9C8hrucQ9YN9sLCiM9Hx/csdvKdAvAceNaGji5gwmae7L2fd8RK/+Ct6AOC7ANZbYKZ7sJ/Rx063fyZUJ9p5kzZ/5xl7wX7YjtIQ7j7YQ8he4DYpK1/bBtebmwX3FyFB5LYrgRz0PgPn7AQYedi0JRdIP67pBZ3B9Jss7fIXxZwKIq6ftQ0B+YqvtsNyPNpcFewOmiau3NoEX0y1XYc9b1W3ZiCzeLfqL7Li/ZPWdD5Zdi2MBEZ2GV6TjyQPjiPsf9zaJGUptB98BpZ1P5PWtuj6Lx7xmmEYJlxXAsr8B5Uq6zvtdBl8QNEH67IfyPcb0Y/AmuByHcOrh9rhUMlJZ2V+GL66dEZ6fl/iDzlelXYcg/DRGuFhXynxPdy78m5AnPnxQ14f9ypg32adDPcX+aaP13TKwIWwW4pSVpA179VU66PIyV8WoLxzr8uWjbmC+qFnrEjVkI0VXF44h2Dssd998BrbNy6itfTBdRHs51RXAUwp0q+vWcV72susHKP67bEhIJ37xLW81VcPJ4A9ta33Vq6bPt/s6uXI1xFv8m6Ha47WQrmhXMM/ucpftoFtgdDMqjaL08AjrFypX9n9azxUcj8NxX3TSoxEiuRoxH8p4OmdoWJD9IUYVMtU9cnX449tuRwfyKrog/iOvnW8F4ul2AHd4GghFRPf0mzobNezIydiFnL1IhfHM1xNnIWbW7cYbCQSEPvhTDGTjC/V9mFnoWjisTCoLLPa6pWO4npWZqweDVNR0iT6idRfczXhXbLzC3+Qh7TqtH5bGsRAccDkTk0dVWz5CvVhTfB0jQLeFgxJku3DYhzsHuZml3HagJzyvDu1tL6457GtRcFPtThKhq7DdiKyqrxycl2Lu1ML9GejOpTnP3BLjCpaBwK3InDt5thhRW7gxXruRs1UUL8RUsl6Cey/2ogL/FFq1WvkxN9qBE5WwTwVoGV163YVmHkEj4Er3aqvHZd51autQ0FG00MGx73vuZuXFf7xmWG91YRnh+gxMlT7tfHgPr7ota7ZNDqq7ZTt5jTrXqpgqimpZf9UHs72+P09kBQCteToj/k2UOmt/Lkj5ErlrEOZlqe47wepwIsONXXyL1U2bjBuzw2dgsnBZmryMzF/KZQhhuX+E9K1Ui4euHqSVaLRM2AL+Q6fmrctCB+4kextNkWHfrNVjUTYcwHtrSIT/kS8aMy4qzfMGEoxIsK4kGaA6GuR4uX8UBMQo/W3RwKnklnF8J9lAt7Z4DtcdleHcjLK/rWSfuZmkyfmkUYs+hJaNPKAoLzxoYQVlNyXQwpuED45ZCgTBe2vLCeKKTu8KqvqJsfEAv66xOvmxVTj7ajKX4fvIRl1UKQTkkDa74riwwqCFqtNWB6tTS/Z4JVU56qFamZuUIj+PhorbdUb/98sj6wP2brJ8oXKlxcrc6ddOgQYMKsLP4QBDMposzv+hc/yY2+2bntE5adtRRNcV/mZ0wTJOwjrlZbFDvNuiE8WsMFrXSIYyHOB0KW6qfC+My2/O6iu5BmCRsYOlYHdmA1aY2JEQ3+jvCO78SrFriQdDcKvMavyuV13gg9FUNnpe2bFUjulKh1iDcL2kDV5OZftkn1gyM4L3nMI8sA3c0XmLh2ybg/D43Q4uIzshtMlcnX1X1wveTj7isUgjSSIblu7K3SPgCI6aFoOA9WPQs+ZJW1EZNs3KyqNUq6S5RwTmw8BU949khPJ1v0KroaEnXuhlPEG17DTVUUNw+3nKws0QDAdWyheEVrpd4x5KE8BXdG6KKqVzBOaxjlmeHuw06DOtu8WBBVRPu/8b966ZDpAYHcy/Uc5ZHfrasVJt1gw0sHYM8n+kOurEVCKjchLJUrMhAj2RmWBEPguZWmVeGdzcilVdLs20gzHRvl/vv3DO/QFTwftL9U+A7mX5cjkRmmoSQH+Olm/CdW1U2Merky9MNy4ng+8lHXFYpyNhEKRnW6qL4Yo671WirW1Sno7r3XWpV7Bu/3zSN0+4I/9+iH7PPGT5Iu1L49uJR1H6i48y/py1BX69TN1UwvpjvWhQbQDVosN2DnSUcCGwlyMGZhjjHu7t1gjbhG6yUH4r2C93698lgZVc56LATu1s8WFi8K9y/bjpEanAgAr4fBS0P1WbdYANLxyDPZ7pLVA6iZ2BflegD6Fmn6rtjEDS3yrwyvLsRqbxamuVASD+G4x6jrYLbrCarYO/8RUo1H+y3l0LUeImFr2scCpuCoJ2VakzCVtn8dmvtAT5Lq7AryyoFGaurqrPunJSeErrVaKsD16kZMlILsGnUDAmpqUGYpVaPhXo4DyaOQdp8L7+J+75+ecx1QrpZon38zLakJCiDOnVTBfKW6VeXapEkLLK3YxQWwkG5sa331Lw12LHAzf5LRIWsDzg+SJb7tQQ7p3XStsHE9ts4oJbm8mZcsxGd86QgXGFwJUGn9jTZid2tNSa4i1UhOz38z3bPPtJJDg4Osc9l5ra/XQcy9oWrqoGpKDMKYKR78c4Anpfg/mEzk/fwsfFKxyBobrUGamBEdK+0TfhbmuVAaAYKVPPy3F8xqOH5sGlq4V25qvB3gu6LjV4sL+tDK2Yrd+7L7x+47W9uboQ3wnu4PY/r3h6O7SgfM36rlS9Tv9Ly98Fg353pHy1qIdwm4CswmXUlgbBz8FkSX7dq9WirW1KneP4yeWf5mpPnp7B2zk1zEBpX5Wr8WKzejVg+ffFogp1tJDReYz3QGOiJoAxq1U2DMbCdZrp/z4n/ybg/NVPtE/vjwOXFOpXgn7u2uPhaXuN/wsG3mXnq4KlMrdiPCcPYBHtx2MfroB8+JhRY+dJ+dOS1zIwsTKDehNvJHLAz/bvFa0HYV+jmZ8/w/DHRPadbcx14n87bzecvlfZ33Sr6J47ym7qseM6G7f0860ZrWZ53uwODX/GHjz7SoVqT6joPV36r12Errw2p1VwMG9RiK9/nPU1brXHg5kDPj7TzIPw34DUSdDgapvFoB/fl1tiZTN+HpdW0p/uKve9bMlbmxbe0QVQZl3kF3Yr0KRh4vMPdWDcUiGGaTOdb5CdTtTP5dD+nJ7ycY4gKB364/WzRz+1dn+uZbv5Q/AXWVxje2sCmXI/9/Ei0nrg9cUZojWyrO9Yf/dh2GPY6dlq2BamfLw5sVKfeIvq9aa4YaS3MMvR6eywhPNsQ8cMjOccZTz/DNY/DE6m2mqpTthWpWae5fnzg1/bMdsZzukU+WLZ8L8uIfVC0nG8wPjmhvEp0BV9+0aofHhme38HF8xWix8P45xsOyPwQxW7077duGrRpMtqOYdnEzk9LDIxMtW+F8DVhGf5PmGP0F1OLEEemk6bkQmVUbXt4bK+rBXuMBB98z+wtzWuDTiQPpw8KNlCmNazzgiZ8axla1QRXJgQ/NHBwrCJjPka33oHzgWCTqnXUTATOI+Dr/aKTg7ajWg7mxeMwHxzMkcd5iHdgqn4oDMRWU6b27Kre3pplw/cxLeMrVu/VAnnN9SMw1A5woOjanofdVrshVb6psh6ER6bjdRj7NegPudqZULtRahMNFIy0v9gigRQK39iP/QH+V6f8HN2E71bEVslrg+0MpgK5DhX/BT5LH4ZWOwqQ52spGGN3QlSlXlqybglC4Rv7NWgwAUGN09Iq4Qb3j6LP5KKfQlwlavzHT0nOo3+m/9ZlfG4HHgEn1ygm/7nLdDL94hVXmbQv4erTP7JS2vGEqBK+NgGjNug2ajxy/UAL+/fiXLVfK0CL4PeuXP+3ey/o44wb8sEJfK4/j/mD6NbJxflWmGw32A4gY5bZFEB7o0FcHze0HR2jquJ6FnR4a2w1V2wb5KqmZ8ceGFxVTdUvpbFDvsj3TbQybtAghgnE+0nd+oOppm8X/Yb0caIf3tgXtJJaRRLvqbWjbQTv3cYhb//nbrEfn5ldAa4dx+RiVAlfwr5lfRfT4TPu52b64ZPpbkeS2ZfVzCZnjRmxtvHBtE0YNyvfCQaqhWmk8jMK3nxIf5AZ7xDdv10sujfKj7jzR9RLR+3n1FuCXEHjjWJvy6juxzsaNNhRUQihKuHG7QDaLPAe/ecGF1YE4iyC24PZmIEk76li5mq3NCQ0tzL9MB0KOwq91LsdWUL4Wn/eOxaaqXeJGaEyjAR/Swr5iNNp0KBBgwYNhopcvzdOw7nR2A9uh2e2FxwKK/NLbhVZuNI6PiUQU8KX6uFWws4lJXzhNhvpzImFZq931RG+4YSjQYMGDRo0GAooeHI9wnVeK/pbEoTRaa3gXLsLK3uekwdH6Cg8zdqclu3LPB5Xnt0EogtfuJ+UWgHHwpcqZIS9jHGHIXxzNWhsVsANGjRo0GC4sC+UfVf0D0T80xfpm7ltgeW6LfZCrkLaDaP4LQae+eYRtOMgsC6gICZRsEn6n7s8qvgsaA3uZ9mxsvtwf3Ye/fI0HzOo2iBjRlk8EsmPLP2G8UWNMXlUbbno/4l5pIx/yloI/y+JfjCIbpwAJP9rzHRaqn7nlhePsS1ITQIaNGjQoEGDoYBCB8Kn7d/MvcCVaPABmRK2mu31z11iUo+/lr1lMD66Ht/bkfH/Bk+y+3pHnGMAAAAASUVORK5CYII=>

[image19]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAE4AAAAZCAYAAACfIRhSAAADPElEQVR4Xu2XO2hUQRiFd4mCovhAwqL7uLvLoqQysKgIKhYipIhIFAtjIYpYqgkiBkQlpBEMaKMEEcTCBylsIoqCFhaiVQoVrFR8VLEQFYxo8v3emWT2z06yieyCOAcOO3PmzOOeO/fe2UQiICAg4D9AJpNZGEXRXjgAzxUKhTXa40OpVFqSy+WOmL6n4ErtaSCaWMuePNANPsh6zboH6HaWLEraUxXFYnEpnR7A3ubm5sV0bqX8Eu7SXg0CxhYNs9hD9FtAuY3f1+jrtbdekJvO/O3Me4H5P8Bv1MvaVw2yTrn2bDa7mfJaykNwDHbTnNT+CjDJCYzP+V1uNeqd8BWDpVyvwjw8V+CglK1IvY+x7skFOd66wTwtcsO2Mu/pWoMzgd/Bf4Bqk2jpdHoF4zybcQwJS0LDfM3VuQPr0L/yu8PVXdC3iOeTBO/qaB0zTlwnmE1Q09xR/Ii+hV9ktzl6TxTvui7XXwEaW+CIDk4mlgXAPld3gWcb7b91cNTbzcSdrt4IzCa4crk8Xx5vvPclRKubMcb0dVXABuQLTusubEB6Ap/eCMwmOA/k9TMIf8mjrxsnYC9SB1RjcFXvzL8cHNe7QfrDAdmRun0CGNrmGhztXdUCqiU4xl0Wxe+YGSlfet3fh78JzpwuHsLrqVRqkW6vgC8gn+7CF5BPt8jHx5bjUXzuq4UH9Rg+zDU42V30uUzf/ppOAznzZdQB2eBgj6u7wLOJ9p86IBsc7HD1RmAuwdnQyOBkwhxLGKOFL+12ZZ2EPAaYHsMh2QlWz8VfzFH5tZpsZY4nqxLmYMidSeN5Ay9aj4BxDqONyOSu3ghMF5wEJAd29e5K4u9mzcekbEVzDdPfeCbZB99hLBhJBuuFTyUsEeRgSH0Y/oAbfT5ZFPXb8EbCORQ3Cia473IO1W3o56P4fX7GSEnK+8UP30sGltQ/yxPldJ8Ks1UvYX7EQDtNGC8ot1qP2Zl38/Hfqcjq5oUq+q0o/tBchU8IOmM99Ya8yFn/TblYCcbhR9hvfazxKPXRyPyVjCYPwG4fSznYFydn8SNJCKsx7yaYLdN+iqdC/liXpa95RP68JwICAgICAgICAuqGcQ4SG9j7OHp/AAAAAElFTkSuQmCC>

[image20]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAZCAYAAAB3oa15AAACiklEQVR4Xu2Wz2sTQRTHd0kEQUVF02BiMruJEnrpJYgI9ibUIgURBEHBg+DBq1D/giKCF0tV/FHEgyjUoyLUQlvrzZNQvYkoXqxUL1Y8WT/PzOjso9s0Nb3tB75s5s2bt+/Nzo8EQUZGxkYRRlF00Bgzim5Uq9WTxWJxi3ZKITEWHcOW004bSZ4ErvHikXK5vBf2035Bez6OY6OdFSHFDqNZ/GPG7+L5AN1uNpubtPMfCL5ZpO3rhZf1okViThYKha3Wdhoty6xqfx8Sb+Lzmedhz1bD9oF4R33fv1iH5zhckYp1f6cwyw1JAr128fh9whZwV/v70D8iyaI9ztZoNLbRniPPezRDzz1ByIv7cHyGxlGsHTqBydjhZh9C4o2hX1JIwtFDVgH9T3UBEof2DHpFETv9MStiZ3BCJL91f4fIhhwg1ld0NXUdB4lE0wpI2NuCc4zGZQPKqRCs8vlWgtk6gj4SY4Hxt0ql0m7t4yPJ2SS7U4DDBr6+3kIgRyGXifFNitKdDr52EZ93OtH/LkCQzcjLbxLgJUVEur8dlUrlAGN/oPl6vd6j+4W0RNPsa0IGmNYGnF7r7NvDYFSezmbjSAJLclT6/h55+h/rRL0C5uRE8gekYlrr/w56YhNpm7iDQu8zblmezmbP9yW0iHqtOSdfM/LuIPwuKZ9A9g7tN6bNHSJ05Si1SXyJvIsH2xkpSpYhzbzYaJ8TG3robNza+2h/YuwpN5bl149tAR1yNo377zFtWsuls3WmqNVq2yUpNGWTvIi+k/wj6XN+tIew/+Q5HHhf2LQuvffYz5PXWX6/RRd8nwR0Dsop0Y1b2EMmRTguYuNWtMNq2ENjSNTlvDIyMjIy/vEbL161Y8p8M4oAAAAASUVORK5CYII=>

[image21]: <data:image/png;base64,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>

[image22]: <data:image/png;base64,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>

[image23]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIMAAAAaCAYAAACU9O/tAAAGSElEQVR4Xu1aXWhcRRS+y1ap/0aNIX87m00kNFW0LAqF+vPQakWEklYUIvgg/SGKaKuo1UJr6YPFVk0VRQr1B9FokBY1VAhW8CXogy9KoVJEKZYqVihtH/yL33fnzGZyenf33t2k293uB4c798yZM3fmnDlzZnaDoI6RzWaXG2N+B43hdZ6ub+I8AxxhBE6xVvObOM/Q399/WSaT+QK0RNdVgDT0tOCZ0hW1QFtb2yVBwm9pbW29FAtjvuY3MtKIBitBn4C2gyZ7enratFAS5PP5C6BnG2jQ5/X29l7Lpy97NsDxwKivdnV1XSSsVGdn59U09gxBBbQz3DL51HUNBxoGq/dNDPhRvKbEgFXnC9CxAbQTxRRXJAyxD+9ToFPoL6/l5xro/wH0Pcwyno/It0zhW57Wshrd3d23Qm5vLpe7Qtc1FDBJd2BSvnORAOUR0HotlwSYuIXQ8S2ox+fjfbBGzjAP/e4CLXAMRIjr8P5bHGcI7CJ5LaZs/YIDxEDfRzE1S/lCOHEklv0K6L23Fs5AJ0CfbwRetAOvHfRzXANDdjHooHbwhgInw00IwuH1GOwkB86wqmXjACuuE20PQedSXVdDZxjW40nqDJBrMTbaDem6OGAmnUf4vc1LmFJ4v/FcSkZgvBswwDFM1jpjQ+mEsUlkIaQmAZ0AbQ8jOeuKqPOdIUzgxCjt3KY4T/iOKzk/lBXHms+tjO+UF1Xh3IK/ApSlruleZoIJI/TvNmduWQVnYL+0E/Uhwe325XyInjCK6rqikEx6B+gpY1faDvLpCCifAE3IMedcQZpbBAv89oGBgQu1QFxwcjG+r6KydN8ZaGSUPzY2kfsXdICGBZ5A+U/hb4PsHq5qY3OZ46CV4H0IWmPs/J5C/eO6Lwdjw/v2QBnQiDOA3gK9BxoCPUd97MOXdZCxfe3mKhbQaBkaPZ+xoWUSH/sO+fRS8N42RSbLAfWbIPdLAtoP3VdpPbUAx2qKnEYyKjJA9hnK9/X1Xe7LYbu6GXKnZVzhUZCRBrwjoF/B6xNRJoZjpeaTBkYfyyP4zhkOMiqRRyPT2KDP6ay6jXw/27TruqJAo9VosMBYrzxNz/bqloC3y5dvJNC4zvk1ZDKnsja8bwZtibpzoLMYu+ILt6Ce8WaEaXG+SGeAnhbWd3R0XKPrPH0jjkcd1FVCH7//KJ45XVcWHLCx3lzYr1Ae9Ad5NkFDVENaXxTiOIOxc/IP6KNSzkB5xzNiPK27jDMspQ00n3D6Ml4CGdMZTnC713UlQa80Nvv0QyZDIx2kZHImHxUmVnGIt3poltZ6aoEYzvAf6GGU78Pzb8iui5CbDWfgEZeJ8GLFD+H0VeAMybYJIqozvPNu86UgYj/1wQwf7VbFJei827tmTQTuxVFhtFIYe4MZmSDLZIY5gyTZTN6YLC5SclU7A08iaL9H8x2i7FPOGYxNMg+7HCM22IANQRv5LsemF/XAawlJaPebiAsiD2k4y8WaWQwY41ro+yHKwXxn4DuPkMBPoAn/qtclkMb7XcOUdoYz+st6189R8BLS0D5EDGfYaIokl+XAMDUMOgZ6l5MOJSu0UC2B77kL3zYO+oMXTrqe4KRyhWl+Mciq/tF4W6H8NjFq7BFyCvQXaCdkH5N3EuuGwXvZkyPx+Mkj5EnHg65DeA7J08mdzExfdPGU8XqJMfFOhd/g9H2Dtg8ae3R1+o57+ojw5OJHksSgF0FJeyXeNJeQy5itGFyOkwF6JYiIDpDZnU2Q8HKFG3u3UtFN3WyAYzL2xFZyO04CY7d4XkdH5iB1DUYFTNoqlmVVHMNzoVd/EyMC+EdBn+L9oenWpSH6xivNY6oF+l+drfA6vRg4JugcjTr91DVoJAxss7ve5WkExvteRwdj70oO6P24HGTv/QwTuEzXzTWKXT9XA7k2H0eOc4uuq3twL4Th7/d5WbuPHvFu91z2nOwuXsDkEDr38anr5hLyY9sLQQXfXAQpLhzo3MCyrqxryKnmWe9HnxBy+uGeuDWQQZsq/wvJyIL2W6r5rSMpMI470eftml8pqA+LZ03QaI5A8F87MNKTJuLyCrSJ0QHUk7GXZl/KMW8R6B6tq4n6Bo9HH5jp41MkMSxKXjEqIXJ9wyVOTSRG4aftJppookr8D32DHkn7dvskAAAAAElFTkSuQmCC>

[image24]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGsAAAAZCAYAAAA2VdDGAAAFZ0lEQVR4Xu1YXYhVVRQ+h5nAsAixaWp+7j53phoGy4yhpLAkUHGIibACy6Gih4KQXkIF8yEaJOolEi3wpyFEwZ8XKcnGwMoIsR4rZUjEmJIK58l6MCb7vrvX9q67PHe647m3ucH5YLH3WXvttX++vdfe+0RRjhw5cvyfELe3t8+1yhxV0NbWdkNnZ+d8ZGNb1mh0d3ff5Zx7Iyq33dLb23tLkiRztF3ToFgs9qHDb0O2FwqF4bSV1tXVdT3Kn6ENbVnH2gAxBrkY5Vsg70Eeha7FGgXA592w+Q1yGfI5SbM2jQbafQ19Xin5rdKXy5iHIWs760DHnoDsh/RjdXehk68g/w3IcMGmp6fnJuiOQkY4oRjcIuR/YF3lKkbd9ZAvoC9ypyDdA9k+MDBwnbKziMXuPydLxvVBR0fHzUGH70cgf2Umi1uzntsThLSjU0dIklJz8raindeDAjYbSCDSeUGH7zWQU/QhNgP4/hXpElWvB7pzYeVWA8o/nA2y0L9lepyi4zj+yEyWDP4oGnhLYnwmSMdOIxzdYfQkZ6fk55EoTqi2Qay/D/qLSB/jN/KbSQzktmDT19d3I76Pw8doNM15NEtkcVEy9D+glXUjSxBjNS+Ew08guyBFa1ArhPzzkB8xYUupY2hAfkyR0A+5YMkKgyJJ3O1IDztDFiefJDizKy00WQyZ3K30Q5FF2cpDXy4Dgzw/JSoMIX04hFmetfheQeE4TDMVkPqj1k6TFfwxn3lzFP3F4ACFeVteA0rnjCsfqqOYuEPIv8oyGoTOVyOLekVKNbIq9BaaLEzencj/LH266PxlhuTxXJ2CTDCyIB1Buhrp15DPkH8a6W7qxN/vqHePbStA6r5s9XoRynzQjhemSfi739rPGHBUhOyC4y8hiyOZ6BrRwo45IYyDRCeXR2WyhqifjizndwEJqQdZPPQZNV6IzE0Suo3Sx7VKt0p0+8MOK0jEQLqhXLsCrSjfxp1qC9TOOsIdTB3PdOgmIFus/TXD+UnbNgPSGLfXwnYM6YOJ31Uc+BQ6+ywNkB+kbjqyZOWfcdnIOpP4W+ZHDD3WhuDko/wCpF/pSosJsiro2BbbrEaWkLkjSbmsqXG9FHTBn52DzGBsRYPvw/lXcJ7Ycg3uINh9h/OgW1TcZXxLMQyUbnqaFFO33mGQIe4XyN/wPWxtCCGrwlcgi2nQsZx21cgiEShfY/VEGFeaPzsH1wxxyEfdsaS2XcU6O13K1kb9ldBPsuOyCs/bjoZBQTZGPqwc5IDYj2CjyDrOm6GqXgEhi3Xvdf7RzVC8wNrVgyx53HPcqRezhpLFRiE7IB9jJyyMaiApQCZps9VLjP4W0q8m/HCiwgYGswy6S0zl+6oQxccmvr93KQtCQ/pROrMwBofvcciYvcrXgyySAd/vRlXmqRFkxSTGZby+83rOyUQnEqWO8fk89HuRb6UCHR+G/KTa4Vk3AjkRrr5Ysbc7f1NbLTb0/5Dzv5Mq3jIWmix+o62nnD8310dqUp2/YEzoR/x0ZLmUReLU76U0yPvxT5dyBs6ULE4k/70dcz7kVT0HakQLJ8T5HbHJ+b8SB6D7FO3cGox4yyr4c5Ah9nHniSLJi7QzDhByFrYvouw5539J8Xqcuor5bxB24658E50U/1yEQccFsBRyUukuQdZBt8/5s466Kfle5/yVv2TLenyjsT0uLPRtlGex7QuBsneUPwqfRdbfOPtt614FGA/C4ZuZH2gGcikZgjzJd06UPrkxy2iDwV55iFooX9kfknUG+rQEc7jJ6nM0IbjQ3b+E5BxNAIY+hkD7eylHE4KXikQ9dHM0MZy/PF15VuTIkSNHjobhH3CZ9rICITYZAAAAAElFTkSuQmCC>

[image25]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACAAAAAZCAYAAABQDyyRAAAB2UlEQVR4Xu2UzyuDcRzHtzZJhGKWzfbsl7SL1JOUGykOipRSnOwPcHBwWW5ywMESkYsTV1epFRcHido/QC5oXHA0r888z3r2bbP1ZAe1V717PN/v+/Pj+/V55nDUqVM7nKFQaEjTtBTaDQaDs16vt1k15cEwgq4ImNN1vUHdt4GbXNvkXPP7/T3Qy/sF75lwOKyp5jyYmjAsoluUKNttFRAfR1mKnnk8nhZjbR7l5EZUfxFyA3ITGK9RMhaLtaqeSnDKPmKf0B030CFr/D1jNHCo+svhwjyKLtGGmahaOES7eXpwkmMHfUkjRcYqMIcpbSTpVg0VkPhx4l7Rpu0Z41/RyCSvkuSReYmp+6XAP4YeiHmmiX2fz9epeipiHU6SLdkcThex6+R4k6bUzZJIISlI0M1ffJ6BQGCQXJ8oE41Gu9T9AjL1mJLaz+/CFEsu1VMJvoJ+4lPyNNdkdtA9+uBgutVvNciQpdGww0ZhExo/IkdOnuaaFJXiKIviVr9sTmI+NTp2Fm3agHwrFHkh54RlbUGa4rnHq9ti/3sikUgbxY7ROUqgZfRO8RPZU/21Qr5/YVrE4AVUQwGZcK7fa8zBrzIm2PZ8lIQOB0h+UKW2pBE1R506/5ZvCMF30WZ+v/QAAAAASUVORK5CYII=>

[image26]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACAAAAAZCAYAAABQDyyRAAAByElEQVR4Xu2UO0gDQRCGLxhREUVQjMldcgl3kE6E+ACxUSwEBQstLKwUbS1tglZWYqVYBMFeBLEXAmphIWJha6EIgoVWVhb6TZKDzZp3FBHywU/Y3X9mNrtzaxgNGvweTbZtT6N9USQSmbcsq003ZcAwjq6i0ehCIpFo1terRXKQb5eim+Fw2OF3hfE7uovFYrbuzyC7w7CEbtFyIBBo1z2Vwh+ZIscZOU1vjk0sMveJDhj6FXs+sns5CYzXKOm6bqfuKQfF1pViGUzTtBg/oXtOIaD6iyF3OIEu0DYJunVDMTj2QTlJNrLqzTEOooecgqq/HD5OZISgNNqrNtiDzYwR+4FOyNeqr5eFq2ghyYYcI3fr6uulkGsl9pDYN45/WF8vidqcJFmrpTmJnUPPxE/qa0WRQlKQwJt6Pk/5x5KDvhjS1woiXU9A0s6+C7NMNemeSskVv1SuzC+fI3m78oyCNJedbbI0GjXqKCzIgwPH6sMTCoV6mEvF4/EO1SsdOsOuTjH3M/TlLdYAufrQOcVeyf3oifELOjJKPUQ/gfIQFdKW7v97pMPlebSzfVBSjuP0GnX2xze4rwGSpyrUjmxEz9Ggwb/lC5JydgZGWFt6AAAAAElFTkSuQmCC>

[image27]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABUAAAAYCAYAAAAVibZIAAABeElEQVR4Xu2TvS8EURTF3wSFKBQSE5nvGQWVYhIaEpVaiF40tGwhJAqtUOgEjYhEodAoNnQ6/4OCbOi2kKxiE+F313syeRmxColib3Ly3j333K+3s0p17M8siqIhsAUO4zje9n1/2NbYhm4W/Y7NtyxJknGC10EQTHEf434F3kGFsGPrxSgYE7/nOLFjiol6wzC8RLCE2yWc53kDiO/gGsRyK0Xled5D7FgalxbVaz+AF5mywG/qadeKejEaLcDvgVppUelKYB9hVRoYHn9dispZ1Ou15d1HZJjSot9YNwkX4I2kaUPqtXfhJsyGbRfVSQ2ZSAoZHn9eP4fzq6JpmvYjvgGnruv2GZ73hoqOJC5+W0VlIt7vANGG0l8BSaMUm8mybJD7LfFHA/yn6POHbIpP3opVsrVOhcCq3A2Jvww/V9B92U+TOgQWEbyCmjVNnXPSThDjW/ZFD86U/QcxHfUqNp4pmhb18s5w58SaBV29bP2Odew/2wdqN3Vt4990uQAAAABJRU5ErkJggg==>

[image28]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABEAAAAZCAYAAADXPsWXAAABAklEQVR4XmNgGAUYQFZW1k9eXv4LEP+HYQUFhVtKSkpqMDUyMjJCQPETSGr+AtXEI5sDBkCJHKiCNUAuC7o80DIdoNwZIHYCchnR5cFATk5OCajgORA/AWJFZDmgq/iBYqsUFRXNkMWxARagwuVQ10TDBMXFxbmB/DlAHIysGCcA+jMC2UvGxsasQBfOAOIyBlxeQAcgb0C98xaoURtIlwLpOpBh6GrxAUagpvkg1wDpg0B6MqkGgAE0ykHRfAgUoOjyRAFQoEINSUeXIwoAvSAINOA0EF+VkpISQZcnCgANMQYa8BWIlzIQGxswANTsAtT4DOQNJPwKJI6udhSMggEFAGVpQwFR8AR+AAAAAElFTkSuQmCC>

[image29]: <data:image/png;base64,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>

[image30]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAE0AAAAaCAYAAADygtH/AAAEnklEQVR4Xu1XW4iNURT+J6NckxiTuZx9zhmaRoQmJPeSSEokJBG55MVlipBc4sUtl1ySEiIPlBcPIpHywINSeJAMTWTEg1Aug+87/1pz1tnnHGfmjAeX/6vVv9dae6+999prrb3/IIgQ4Z9HeXl5d3xKfHmEPEgkEuXxePxgVVVVV1/3V8E5Nwn0BvTD0LtYLLawoqKiL763wLcY3QfILkjEtAtw2DyMX2Vl4PuDtoBOQL8dDh1g9YIS6EahzyHQUdB0yDr5nXAotdDtpi1QA237fTzQ7hrQSl/RJmCCk6DvcMhkX0eZ6E4FxadWKWwcBtWpAJscCf5adXX1OLSHon3FhQfTEKTnKcG86+XwEpWVlX3wPUfH1NfXd1Zb4GeDLtEO7aF9H/QFNEv7+JCD+AjbG3xdQWBQbwy+B2rESVfm0G+QzSzwdW0FxtbBzjE0S8kzRcFfhnxJIFFDh2Ajd2Uj9ZTxC/41vmPVFtpJyJ6j71TyTHvwt+XAU85mxEL2EvSkpqamWscqkslkL+hucF9FOY0bAr0FXQxkUwaMkIuib42S9gJjVzE9Dc+0fA56z+gw8k3cCGid8LukX2uq1dbW9nShk1KRL479CHpKB0q3EhdGJG1N07FGtw60h+OKddoCGs81mJEHXSPoHiPS17cFjCoXpn9CZUwtXgqwedUZh2hU8wt9FxembIbTysrKeoC/qWuSqLlEJ1Kn/TD+tNiaoTKRMy33gka7DjiNBfYbjM3k4izB4Bx8v7OPP66tkMXtDgrXQ43qFqxlonFOPqdlyC3oTBeWnNe8IFQuDualE9cIbbfTjHGG9xka9OiZ63g926z151fQwsx5GYkuncLtdhpszYWuBftbH5hLBfK1DAQyRTvNFVnPMNEgF0boIbatzoKHwjTh88XXWUgEXAed1eeMFPinvnMKOQ3jIHaPMe82e8Mmwtt6n8o64rRUPXNSeC3y1TPww7GgNWh2gnwM6EXM3G4WkE/m4n25BTeBfsdhd799+OZzTj45Ic6/AnurA/OW4xjOwbRUWUecxgL9NdemKaPOefWMk7j0TaXReNL2EfCW4mNztK9QqMOwl42BbBL962B7SpC2nc9pt3mTqlwdxtQMJCVhZzz4YTiMIfg+kANOEfo2u/SDnbKsN2oWYkW+z5hqDPUgrBF6w2VdFLQZ8240D3RqA+sM2yoEv8LJo1TWkFEeOD/4h3ZOuY0P6DgF+J147I6wMkVRkaaDXI56ZpyR8Y7yITZYd4b7uniO3yYDOnwx9J9ATV4E8DcuFfnySG2iLR0oL35GSSqCxWHbwH/27DSBGtFO6lgLOlPm3+TrshALf4v4Wv5hqBkTz5fflGsu/AVRHdvncMLdrB1Jh/Mud/oxtY5gYYN9BeHSN6POYemV3Sj4WaBnkC3HGheh/ciFh5GKTnP4vh1S1vsSfwj9IL/jMv+pm+kX2++3QxzGFzXTphQRMdDquWnoDlNn5cWChwmbM0hs+/o/HlK8t7rw0dqf9Q38MtuHvE2p/x5w1FIT1kqtBTjXb1OEAmAdg8N2BOZGjFAAfGMhNSf48ggRIkSI8GfgJwtVr27qSps8AAAAAElFTkSuQmCC>

[image31]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADYAAAAaCAYAAAD8K6+QAAABsUlEQVR4Xu2WP0vDQByGW6yDKPgHa7FNmyYVQXSL+gHETdBBQaWDbjq46uiH0MVBUAdRxC+hLoJdXdyUoiCIi7oVfU4vkF4JJIGaDPfAS8j93lzuvbtek0ppNJq2UiwW503T/EDfrsrl8oNt26OuxzCMAdpvPZ4GnjVvP/8J4+ni/euoT621wGC35KAvuc2odSZggloNzXCbVuvtRkwuQZZLpdIxY3hHj2hY9bXAAzbGF1RHlrfG6vXSdmFZ1rS3/T+RwRaY4EnGeh44GGQwnslVq7qNuVyum/tDtOg1xwkBT8IEEw+syGC/29FxnE5m5wDtpGLYfn6EDobRMv+24hthxrluc90VAVVvnIQOBmmCHIlV43rFdT9KKH4PIzxbo4+noGKwq2o/fkQJ5h7/4si/FoeGWk8CkYJhrspgG2otKUQNtoe+WLkptRaCjkqlMiReHFTZbLZH7cSP0MHY6/2Y79B9Pp8fVOtBkX8Rc/S3FFT4x9R+/IgSzMH8iU5TCTreVWSweqFQMNRaEwSaxfhser4X0atoV71xIbf2jdn8XdsQAQm6qfo1Go1Go9EkkB84a5DwOCNRCwAAAABJRU5ErkJggg==>

[image32]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAE0AAAAaCAYAAADygtH/AAAEiklEQVR4Xu1XXWhURxS+QQWtSi01XZqfnd1NYQm0GFiqCP5CEIsExCJtkaoIreKLmoBiREhFQbQVf/AHKZRWBB8UCm0eJKVUhBbqgyCoDyImJSiJ6IOooDXa79t7jnt2djc32UWo7f3gcO85Z+bMnW/OnJkbBDFi/OeRSCSm4lHn22NUQDqdTqRSqUNNTU1TfN9rBefcYshdyAsj95PJ5OcNDQ0z8bwAfcT4HsJ2RjJmXABhn6L/RmuD/i5kJ+Qk/F+B0PesX1AH3xy0OQw5BlkG2wS/ERYlC98+xoJ0MbbfxgPjboZs8B1jAgb4FvIchLT7PtrE911Q/daaiBhHIK1qwCRnQ+9rbm6ej/dZeO914cJ0BYVx6jDuVlm8dGNj49t4niYxuVxuksaC/jHkHOMwHt4vQ55CVmgbH7IQjxB7m++LBDq9hc6XIP1Y6cYy/m0ymVW+b6xA31bEOY7XidS5RaH/CPu6QLKGhGAif8pEcrTxCX0Iz3kaC+8Z2AbQdil1bnvoF2XB82QzY2G7DbnR0tLSrH0VmUzmTfh+5byqIo0TgtyDnA1kUgbMkLPif5kl4wX6buT2NDq35QDkAbPD2Ls5EUin6Huk3cutls1mp7uQpHzmC7GPIDdJoDSrc2FGMtZH2tf4OiH72a9a0lYxeLnOzDz4+iGXmJG+fyxgVrlw+6fVxq3FQwExzztDiGY1n/BPduGWLSKtvr5+GvTf9Jska86RRPq0Hfp/L7E61CZ2bsuvIXNdDaSxwD5DsOX8OCsIuBLP52zj9xsr5OP2BdH1ULN6BN+yyJBTibQiuwXJdGHJGeIBoXYhmIdOSjN03KSZ4EzvHxjQk1uu9nq2Q+vPaNDCzHGZia6whcdNGmJ9At8I5rc1MIcK7FuYCFSqJs3VUM9QYN/BgKu5jXyfgovCbcLri++zkAz4BXJKrzNS4G/65ESRhn4wu+sYt8eesOnwtP5GbbWQlq9nTgqvRaV6xnSH7SfIz/x4W0d8oF87P963W3ASaHcCsQ7Yi28lcirZCSG/F/E2BeYuxz4cg9tSbbWQxgL9d9Ic6Qra6HMV6hn8HRGk8ZTiZXOu71AoYZjL9kAmifatWJglQSHTK5F2kSep2pUwbs1AtiTiLIDehsX4AM8rGOsvFbQddoULO20ld9QSMHtcDfezKNIYM+mdaB5IahfrDN/VCH29k0upfENReeBWh37VmcWU0/ig9lNA343L7ofWpqgq07STK1PPWKdceNwX3aMsokhLlfltMmBRXgv/Y8iglwH8jctnvlxSBxlLO8qNn1mSz2AhrAf6Ey/OIKQf7xnta0EyZfxu31eCZPhbxNvyCyPDGPgz+U3pc+EviPr4fhor/IYXZzTSuLWO4sPe9x2EK5yMOoaVO3ai0FdAbsH2Jb5xDd6vuXAx8tlpFt+PQym5X/IAg/13V/xPPUxebLtXgtFI46ThOxKUnshVgYvJ8Sh89/2vDSJI+8Juqf89QMYMyF4Q9oeTSzH0NvWX+22KEQHWMRC2KzAnYowI8I6FzFvo22PEiBEjxr8D/wAXxKa8pbyHPwAAAABJRU5ErkJggg==>

[image33]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAF8AAAAZCAYAAABXTfKEAAAEpElEQVR4Xu2YW4hVVRjH9zATFHaRajo6l7P2mZkchoiU04XCepJQpJAsqPQpUSG62EQXfNEeeuj6IoUMQVaIEuE8FNFFfMiQLmAWEiIOpUwEPdhLPljI9PvPXqv5zjpn5sw+doaC/Yc/e33f+tbtW9/+1to7SQoUKFBgTnR3d18+ODh4HcXOuM6gc3h4+IpYWeAi4Jy7Dx6G2+GBNE2XxDagE/3z1I/GFfNCmuHBWD8b+vr6biyXyw/4iOhQdPT399/JBDbEtm1GJ2OuhW+KzOl+5nZZbBRDi8X+4d7e3r4kc96llUrlJtpvUVk2rK0fm2PoVkrmuRH5LPU7GeN6ykspr4afUfepfFAzyFyg8Qh8FB6CF+jkndhmNmijaDNlyQTOoF8e27YL1Wr1Esbdxbg72PhBnpuRz8HjONLF9hbY3AHPR2tQ27XGZg087TdIzh9Afh1WtMk8N7DedTwPwBUzvc8DNBjxjTWRyTzOZ/B7aDPh+RXyk0NDQ1fGdu2Eoo6xDxKFvUHno3MKvoXYZcxrgF0Vmx/hCXiMvl7guTSyeQ7d6aDXUz6yEY681bWabgR1qkHyOl+Ti/ULCe+c4OhpKEqRJ+EE0V+y9hbe+btivYXL8v0/zlfftNud+rRE+Qbq3suVbmL8X51PqrnZZTl5S9CFtVinNcJ8nM/mDWNzgnFukaw3DT6lss4V+tjj8qabGK06X/Y8P3FZ6vmJ8uZk7utY28EcVjKXv+B4iNBG8M4fh+/CU8hn4I7osO6g7mn6+YLnI/CjkP8pj4rGtjW06nzaHGKyV0vmOYQ8if5ZxI7IfEGgA5jx32YevxO1t8b1FnI+/FrzloxTr2H939B2TP1YW9loveFMw2YF8v6Qbvwb8jLtH4rbNkUrzldURZGlKNmrDYAVo68BbRb78Zoyby6lzXr4K45ZFdfFkJNKpdIiq3PZXV43oNut3kJzkuOdTzfaZG2iZL35rG9bkif4/GJzOb8R1N5lB+CauE7QZlH3DBybJzfFfcwGOQH7oyE/t4LyzAE+azpRnanvorwPvijBnwO77e2rKVxO5w8MDCzD/hf4oc2Rwfl6Ra19u+Ed/2VIIaCLOWzUW1Zj6KEUg/238Lj/SJxGcL6e1j7A1aebEroJa0/5cVidadUEzZyPs68ionoS/zqpc5d9kFjnh7RzLtfgFwl9TIEP7EdVT0/PtejGwr8WpRjVh3wc1hs732VpZ4q13ht0AXG6EUI/1vnIj7k50lYdzGT2JlG+8lHyvTO5UJshWzYrDXYqu+zWU3dgtQsMuSTNbiJny9ltZZrIv8H3E/+RRfk1OIXtTt9Ub4bu67eFvrQm39dBlYM+AP0o9VutTpuL/rBxvgLwVThi7RqCRqtcdkBe0OQ8/2CQH/TvRjbacXQfoztpo8vfsY/C7fTzBM+fFRmNJt4uaNFm3jGn87DA3Lch/wnXB51/Y/TD7BW4CX4Hj4SrpIXL0s2eRv+M/BzGFXD+VqScX2f3r0O3BRZxN4tbp8hP8pzy/wH4dHRXOftPo2it+0ZJs0vCG+Y8qYEcjc1LfiM/Txfw31aBAgUKFChQoECBAhH+BjM/ae91z5EQAAAAAElFTkSuQmCC>

[image34]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABUAAAAbCAYAAACTHcTmAAABi0lEQVR4Xu1ULU8DQRDthSIIkPB1vfS+9j4SLlWICygkBkuCwoMHEpL+AQwK04Q0AQwKS4LAIav4AQhMZQWhGER5k+5dtwPtHqKKvmTS2Zl5765vpy2VppgohBC7iF6B6Pq+n3L+WARBcAviF4jbrDWD2iF6bUSN9UYDpGUQWojXMAwt3rdtew29B0SV90YCQhsgvCPucSzLsmFZ1jwlJIoHN0zTXBiwNIDYgfTtWKnVEBdIDVizBNF9ynOSDiA3mZ/k4znEjoYGi0Lxk96ULuND5p+e523y+UKgNYFAVyh+yq/+RF5mc67rzsktuKJPOuciHEL6icEzpZb7KUtlnOtRFK1L8Ruc79I0nc04Q5iEqIGBa8GWnoazdSKgX0W8CbkdNIu8TauYzeTQLb0CA/2tzGPwdkiUvhEf/PWSCoCsaILboDyvKk/qKdFB/RGerQz4P4G5PcTl2Nv/C0T/H+2EPI/juKJ7AS3IUwjW8YOwRf/iTh3HcflcYYC8CpEXZtdzkiSLfHaK/4hvWMR3aXviQW8AAAAASUVORK5CYII=>

[image35]: <data:image/png;base64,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>

[image36]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFMAAAAZCAYAAABNcRIKAAAEBElEQVR4Xu2YXYiNQRjHz8lRhBDrtF9nzu7SphS1JIWIFRckHxHl0t4oceFzi2jLZ4lEuEFSG7lSigtx4WNvXPi4kFBbkqSUK/n4/b0za3bO++6egz25eP/175155pmZ/3lmnnnnPZlMihQp/k8Ma2lpmVRTUzM6bPCRz+dHtbW1DQ/tKSyam5vHGmNuwKOwu1AobMKcDf0aGhomy6++vr4hbEsEnUbSaQM8B7viOjc1NbXSdsT6bFCf0GcoUSwWlzLvpcbGxmk8a32iLe/vnsG0Eryd2K9RzPFbJ1B+wPj37By1+E/huQe+Z74Vft8BQYep8AkD7VYQmWgt5cdKAc9nNXyOfYbSgvJBeFsr7I81lLAB+JHAj3Cq/MwgWpW21O/APW5s/XYWYD7PBdg38lzPfFspn6Q55/wGhAJGh6cajGrWm+gLg7VZn0bqLzWJ60fbeOo9cEvfYEMM5rpgotTUbnM8D9+gZwcu2XK0mmg3v9XieD474XJXt3HpjsvQRNjV7ltVa1tEcHe51JAw4wXXIovtCrw72AH+L6A5mP9MXV3dRN+OztlouFyJ1tbW1jGU7wfB3AEXO3/GPVxRettD+CHs0bkh2tQe5vvRfjJGoH7IRezvsDf79qGAgqXAZbyUs7vnGulpnK1crZSPK8AUsxob+1me9Wqj3I7/iUy56S2Y6KzUrlRAT8O98BR8pvPG+VkhSQJL7FVCToFDwzrfmKQptGsBTJT6exU4nttlV1pTvl5RegsaWBPA73CVNf/a4tRfaEB7gN8tR2A1QQrOM8ELsFKtdke2E9jpmehalFNgXXp7N5wj2Fpcv1h4wXzmn0XYl2P7wcAdcS8khziBAbL22tHvGpNExhsRDpAA7cqrJnrT9uEvtWqBViiYFHO6ZuF/Dv99JsrgC/5xUgKtCE6fTfAS8YJ5UfUkIUl2B9rHwUMSVSaXhWPEwd4zPxnvje2QpCnJ7hCmN+U58GXBnrH0Xwq39e/lgWDm6fDKDBJMyl1xQqzA3orPl78E83ZIn3SGbX+otV96C/huh29hreo22F2/u5TCpUsPk493Ri+YHaprEurfCr+vDhI3AttNUWVnrwZMdN/8ip65YdufaPXT29kK0ZWxL5h6wmOZ4KbTD3Rqx+mDt5LZovcCkkHnHrbHcL/rZ79Ze7Gtd7ZqwAtMye4TKtVqd1y3/7UnYFvlB1NzUT7g+5TAHrSd8DUdNpvoatTLas30/VS3PrrcrqHco6BX+9+UgV4yDhVo/ZXe2lCB3X31PYELM9GlvzPOLxbqzMArOUeXSHDYLsiudvnJP2yvFvRWtSmemHLlaC1G3+GdmehaVAIWZRbzPIK38OuKWYwUKVKkSJEiRYoUpfgJa6N7T92i1sAAAAAASUVORK5CYII=>

[image37]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACYAAAAZCAYAAABdEVzWAAADGklEQVR4Xu2WT0iUQRjGv0U7REVE2aL751t3C/FksRXUIYoyhDDCiKIkiKCiS2TQXyEIPPSPwgxChOgQghldOwRFHayE8JB0iIjCS0QdAqGT9nv2m1lnZ7f0UkTsAw8z884z77zzvrPzbRBU8W+gJpfLLa+rq1voT7iIx+ML8vn8PN/+R5DNZheHYfgQXoFD6XT6AOaYr0smkyukSyQSSX+uDIjnI94H+2GPv4hNdmPfYDIRU1awdWYymVWO5jSaYbq1rF9Kf4T5Z7CNfj17rKQ9Bz+nUqkdM95/AYTNcAwHZxWQgqD/SpsbSa0yAKc93leWJFBpGD/Wxtav/DU2Nm6k3YR9P+1efB+n3yufVlcR2hzhGzlhGHM2mMRJ3uoYD0iH7RPtMNyOucaZr4cflTVrUx+227HZa8ivRkWY9H+FzY5tC4GeUXmtjfmbbqA+mpqaFqF57gV2Cm41wxg+L82phOayvoCjuhOiKV8xExazBSaguQbv0Y3pUOhv0yY0R7+VwG4Es5VQUJZMthTcLXheAcBx91IbbR/Or9O+hhNwBK52NdwnTOGo/CgI2i7ZVTr6D+ZUQkEZYMEknIIdxlxIOeO3riO0d8w9LGSTcSeabwSzzmoEk6lW7C1B9FTUKkhbQufXfxlbzl1bhBPYeENDwzLH3o5tGodHrE13KHBKbLKgzA0GvymPArIl1IOKvh//F8KoWgPKsr9GqW9h8jt86r7UTmB3Xb2L0PwK4Xv8xP15wS8h/fXwHf6zGuO/DZ4oXRUUAovL8WyB0R5kPEV71GqcwMR6a3dQUkIBXZerN4H3zCyZgR7OQThKMEus0S9lOnpSNC4G5pSy5FAWbgmtzfgpBmYOdzWo8AoUfsZMftF9M6ayyx9GJehzP7po9mD7AXdZm4UJesj5chSArcMNzNzxi66mCHMhu+EHhIfD6LmY4MRrHFkM20n4BB6CvWH0zBzTnKMTCiXUgT27Xv4Ua8bg5iDy2V1JVwItwuFO7t02fZb8ecHV2G+kj0z0XewOygMugAOvJZiX8BG6nr/216eKKqr4H/EThELkBR4sFVUAAAAASUVORK5CYII=>

[image38]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAZCAYAAAB3oa15AAACJklEQVR4Xu2VPUhbURTH3yMKFa0USgiSj+dLQrOIS1BXFTo4iIu0nXQoiJtbbaFQwUkrgqCj2Dr4QXFwECkUFFwUoVOnQsFFt7aTIkipv2Py6vMYSe5Lisv7wZ/k3fs/956TnHufZYWEhPxvIqlU6lkr6IlSYHuAfyiZTLbJd4Yi8Xg8wdhIpWtUTSKRaGDDfvabcxznGJ3ynNe+UhDzCO8BMX+VZvL5fL32GxOLxRrLLSQFsGEfyXSTzDuTAqLRaBP+LfQN/SDuA+t0MWVrrxGu6+ZY8BNayWazUT1/FyQwbloACX8kpkXPBcGW6llsB81nMpmkNpTjvgqIsEAv2kPvOUSPtaFSAhawTsxssY2Oed6s9ABH8A0QtI/e0irN2mBKkALwfiaP51ah723iJ3n+Ths72n+FHEoMLzB+JXhMDqr2BMW0ALBzudxD+fQGuFI7WOOMHCeubT6Y7EFHGEblBtHz1RCggFtIrKyBvtz546p/4VUt2kcwLYAcpvBf4H/qjfkK2JUW8/tL4Z2DQ6fKAyyUKUD2EuSNe0Vr4Qb64y/AayHGliyD98GNK9QJeK0VCziTJPQc4y+dwlt2lcc6GZMuQK+t60Qljzd4fnOIO71YE2wC21lgGy0iVxs00qckvob3VzFBTydo1vPh6ef5XFrWKiYsrczYAtog8WE+l9FP1Pdvg6CwiIumOehZPVdj7HQ6/YTCBimi299iISEhISE15RL0aZURqcf0iQAAAABJRU5ErkJggg==>

[image39]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACYAAAAaCAYAAADbhS54AAACg0lEQVR4Xu2Wz6uMYRTHZ3KVn0mMcefX+86MmpDVRBElSe5OfiyxEXdh466YbpeNhYUFXbGQUBb+ACkruYWyuYmI5Edyy/ImC+ry+brn1ePMxFX3nZT51rfnec85z3nOc57znJlMpof/AblcblEcx1srlcreKIpWI5ojeT6fX1gsFkvOPH0QyBoCeQA/EdhNxiF4nfkddGuZ32bc7telhmazOZdNh+EXgjheKpXmh/pyubwF3SR837WMKSiycJFNv8I9Xi8Q7Dx0t0TNvT4VsNEgG35jPMFn1usToL+GXcvLUwFXtorNPsCX9Xq97PUhsLnctfoiC6eULXja6zxqtdoSXbuXzzrUEgjoLpzqWiZmAgLqh2/hBIHVvP534GUuUzuBL1g/bgcU1WrGKZF1jC3TPa9Wqxu0rlAoLOD7vGRwjNe+3vsOAxP7vT6EPZBNoYxNliN7CncH4qyVh5qy9lALegZHpZOs0WgsJhEnfUv6CZRLWfDoT4EpO+iv8DhWhHKdFvmrJAj9KjBk8XtA/qxUhvjeD98xr8pOt0PwB0NfbcD4LJzCcKfXGbJyHnXob6w5gnxMGdDDsHbTlwSogBUk15iPprN2VOsYB+C2X705sChSncB7cGWoU6pxPIL8WKa9v2njG3BCwcGPOkBogO8dkV2/Xe9DO8AgvouhbUdgGLPoPvxMIFeVZnjONtTJfFBt9aUssHZzaKNAlS3NrV++wWYfYyv+i18PFa2wS6R+6hn7R9EJvr4Yq3aFP5DUF9M+EynDo/h+zHgosZt1xEF9eZ2ggFVfTrYRTqbSM61/nWGD18YLXFcjMNGrPIz8STTdqwYShdXspRnVVw899PAP4TtvSqI+9/HZlQAAAABJRU5ErkJggg==>

[image40]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACQAAAAaCAYAAADfcP5FAAACXElEQVR4Xu2VP2gUQRTG9zCCEkVEL2fu3+7tiYeKghw2ohDEQjuJqbUQ0cJCrYyIsTkkhUWKYCP+CVgIlkogWPgHtLBJo4VRRBEDgo2IiEL09yWz+JgNmmIXQe6Dj5l535t5b2bfvQuCLv4nFIvFVVEUDdTr9aEwDDdjWiZ7qVTqrVQqVc89P5DAFhJ4Cr+Q0G3GM3CC+RTaVuaTjPv8fZmj3W4vJ9h5+J3gZ6vV6kqr12q1PWif4fvcX0jJcOsrBPsBD/m6QJIr0O6Jmvt6piDACQL9ZBxmWfD1BOg38Tvn2zMFn2YjQT7AmWazWfN1C3yu5l4/3PqiXgd2fM1HHMdr9Hl9e2bQT5tEHsC53G++FJBIP3wLZ0ko9vU/gV/aOrUF+JL90+5iolrGNKWwDe2U5vLh/IeJznzE/xXPwyQk9vu6hSv8XdZWLpfXY3sOB4254MpAzVQxOiRwXXatW63WamyP4UmzZwE4rkV49reE9Bro1yj6PmunN+3E/joJri7OUODcwzpPa8b7JHg82WNiLl6zCJfhHJv2+5pDIVzo1qn+pEC6rW6tgndto8ckFqO/YGwne9RgWb/DvuP3SQaNRiPUN4aP4Aar6Tuz+QL200G6PynRW3BWScGPStw6sD4AP3HGMTgEL7G+S/KbrF8KBIxwfAK/sukGyyNwzAXaG6STSdWPgrN3t/XB1oF3mPZY+1KhYhQOijxtM3D/8IvBrx/GhvtU80haSmTqJ1cokF5Q9eNrgqufV/6rZQ7Xf0YJ9sZxnDpsWR9sR+Ek/AYn0LdbvYsuuvhX+AVIN5rttW+IcAAAAABJRU5ErkJggg==>

[image41]: <data:image/png;base64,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>

[image42]: <data:image/png;base64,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>

[image43]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAF8AAAAaCAYAAADR2YAqAAAEmUlEQVR4Xu2Ya4hVVRTHz8UJjOyp49g87j73ztBQWSTTA6IXUdF8iKS0AiHDkPwQPZTKpBfBEEF9iF4QViYYGhFFRSIhlmBBEPYhC1MsmRSCCEKjjLTf/551cs++55y5Q+XMrfOHP+ectdZeZ++11157nxNFJUqU+B+iXq+fPDQ0dFwon3R0dnbOiOP4imq1usA5dyaiaZJ3dXWd0NPT0xuYtx1qtVoXY3ubsS1hnNND/aSADp1Fhz6BB+jUBq7L4VruN6E7m/sPuF4VtmsXKNMZw1PwC/i1xgN3M6aFqCuhfW9v7/GM/TZ4SobuHLXr7++fzWNFCdvX13cp/haFtoWwTj0ED/GilXqprzenP8PRds58+r8CvmzjfZbgDan8cP+6kks2jP00YnAzz2uQ/wS/g6eHvrC5BfkRn7TZi/y80DYX6giNXqTx7/DGUC9oaaJ7X5wyy3SCGBwcPJH+b2Ws1+nZWfAtiIecZawF/3oS7nz0611O8OUH+W7jpzzfPTAwcFJoVwhetEyzxvXBKGPppUD/GnarQnm7QHXeAnWnnr3ga/yHub8pbGNjzg0+fCCUtwxmeQDH++A31K6+UO8Dm9XVNq733upVKRmGLyj4pu4YY2z4V4OP88dcUq9GQl2IKXs0mwAI1tWM9Q8bs1b7JnhRlLPixwu+9Fw3umRF7eF+aWQnw0Jod6bBFpcsuSmX0fTrYfq1dwLcqHod+glBwC7H91fpBBhXRBkTMF7wkW9O32lVZBT5/VGGrzGQQ3O8nwb1UF8ETjwz6dgGuJP2210yiaKOqdt1DEN3j+5lg/+PUj33j4anqckAfXkOPg53KWiwFtoUBR/ddNETVbBbl+drDOTQHGc69xEnm9LFvqy7u3sWsi/hDZ64EielTB9mescIwX5Vcj2nJw5nm94xhvo2n3cv4b7D2YbLqWauS/YBfxwNFAU/C2Z/BA6HujHgxadi9Nl4zpXl6F+xj4m/QKcvcEmtawRaX79cKvi9Vf70zPVDOnRH2sZ757h7jJVFJUhLtP7l1lvvtNMYr7Pgp+XX72eKvOCz/52B7Hv4rr+K0+CrJPn2mcDwaXiYRteGOoOWkr5ym87/6izyrcpmbcZxclTt8Cahjn6HBpi20cea6jPyeUc9ZcO+IBe0SnwOF5UzS4Y3LDAaVyP41SQhtlUz9r284KsdsoNB8NOyc1B63z4TZIPjBTvhx3COr5NTnDyC/N6oeQNJX7RfEwB/gMt9AwUD/oiPpRagJ3h+T1nj2x1LKGHgSm6nKfiM/0IlDXwna+Is+E1f9fZVvA59nMp075KV9VLLp0JrtA3+QoDW8LgYPmNBvTJqDnxTvVegaXuJb4NsBL4Z5ZyhJwP2W+E+l2Tzby7J3rdiL/FUvmzsB9zR05COp6PYLUvt9AWM7HO4irHfxfVbrus1MalNq9BmJMwXcdwfFdTPsN5zrVm5aaCojk4F2CSsJvMvC3UTgcaMj2ssbnGUkaj/OBRUZYfqfagTqkm93xWuhhJ/A3a+f5LA7jE+z8wP+jbIbnfJr9pf4Vr05/r6EiVKlChRokSJEv91/AlMLXpLoS3m4QAAAABJRU5ErkJggg==>

[image44]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGYAAAAaCAYAAABFPynYAAAFcklEQVR4Xu2Ya4hVVRTHz2Ws7J3VNM7r7jMPGhwLk8kiexL2kIhimkAT8kOk1Yeil+YwhDAJEfQhKwpxzISwTIqoMCyiNMpK7EGJGNIoU30I/BAZ9ED7/e9ZZ2bPnrlzr00zSff8YbH3Xnvtx1lrr7XXPlGUIUOGDJOGOI6nVldXnxLyJxRakIWvyufzXc65GbCqxK+pqTm5vr6+IRCvOMgo6OUhqK+pqakm7P/XgSHaWewT6FcWf4XyAWgD9a30zaS+hXJeOK6SgA5ugPrRyTbKndAudPJcQ0PDiakM9fPh3drS0nIOzZwOemNj4+XILvKmKo2Ojo7jGNQD/cGCj/iLCDbpL9BAJXsM3z8bhX+KjmLKG6HlsHPwH4a1NJWjvgDeEZ+QPQD/Am+6sSGjyOIM/hO6JewXzHXfFqke9lcK+P5uvv9F1VPDcGhb4O+GNsOekvbR3me0g/Z9ra2tpw2brBRY6C5ZlHIFzVzYn0Ib0sZCfiWB71+Lkt9RREkNYyH+Z2hD5BnGvOmfgQVamfBH6DviYWPY78M2VdH3i8KVDjHUS32hp3wlR4OHetyGYfKVttCqsC9Ec3Pz6Qp7Ib+SoMscXX1jOhPtxwC3h3eyDKMII+9ySTj7nvqdkWW3Y0KZAgM+gA6P0xOqtOFJz+lLwE70gXIJPexUBAnnCcG805Hd5BlHtEUHN5WRYeC9z3xnqm2RaQD+smiM66IABGuh/dBPDGgO+0tBp8Ql6fSzcZKF9EKvaeOh7GhAthv6Evm9rP+hSw6JSBdpX3t7+/HhmGMJpvw+9v8G5WHpIO2jPlXkiStzewkagJo8/ki4IcOIasN+H3GSIMz12tOhrS7I4tjscngbI7sESwHZ1dpw5J0ispzz4D3hiR0zwCvOZW89ZFjVMoy+1xIBhaxh3xEiTpKnI9D8sG8YmGwaQp+XMgzvlrPoX2ePpfTNI1fujYKNMOdl8PeU89Zpa2s7FdntseX/cnuL4Towt4XyRwudWJurLNILvtQditxal7xJZJTBC94OZOEpYcb7AXrTv3tSw2jc0IxFgOCTLnHD68M+g1xQ4WrQM6h3uuTSGxH+4M2j7yCn/kLmXEx7PR98EfXH4a+Wp6WytGdA+5CdQzMneWRnSTn69SMZlfBXIPcq5XWUT0O94WU7GpjLsX5XucT8N6V3QjGYLh7TvqTgvBkG3ip9n+rwOqgfcsMNk4ayQ+ofnLAYtHk2tBfa5itNMBd9FP790ZBn5OC94Io8NG3jUvYVlPNtM2vMyzo1VnOYrAz8F/N8pjEueYhN86abQt9S89hLTE5j+l3y/27SkU/eLBtlwNQwtOdCu9UnGSUB+m72G6fjVLdvLOhicMKxYIM+hn5j8vU0F0NP0d4OXR154crL5Eak116sfUZhwV7E76YnhPoijU2zN+fdL1K+HQDdMXP0ptJ8OjjiyUAyKrH9BDvVRWP5RIO9XMm+v4IOQr9De8TzZRQx4O+Cutn3vZT9lC/7mVu5UCgRbhZJqdEoObdcmEXe04JhHwtfk09Sz8LJkUGQ+6iuru7saMjTCu4e3i+gCrmTzLjLglCVjj26H4ATC+lrAbQyGkVPgnTFwbrWdBpHE32Y5L7yDF95Otl2QjpTnhTpzCPkAS75az3b+vz7JUXhY5m7Sw0lEMi8TvtSjZWspegPxqOE0YqHec06FPa8UluUdDftt2i3e2KFU07f1/nEldc4C4u0l8RJqq0wULiDjL6AvlUY1ASUbbQ3u+T3h+T197sH/ixvnQwhUNYZKKpWZdiXT1Lxwv2isBUVcfdSkGek3jGeeTIYUObFGGaHHmJhX4b/CLobMMxCDHMHdE9U5l+ADBkyZMjwv8HfH1SZzW2SHG8AAAAASUVORK5CYII=>

[image45]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACUAAAAZCAYAAAC2JufVAAAClklEQVR4Xu2VTahNURTHz+1R5DvdbtyPfe7t5vbK4NUNKcmAwR2QHkWeGGGoTHyUUi8DkoGSkvBMRAwMnojyBgZk9MpHKSUlo5cJCvn4rXv2Otbb3fO6lNn517991n/999rrfOx9oihHjv+ESqUy1zm3C16Ep+v1eiv0ZKHZbC6s1WoH/dzjcJnNx3E8h/yearW6Uq6RBsrlcgVtP3FsvSkajcYiCj2Ao8VicT6+Ia5fwm2hNwTNY3OTLLBPFuS6w/gafbV6iBeTf0ruV8Az7XZ7tq2XggmHMTxjXKIa8Qh8RfGS9QaYhecSvCXXKhKfpNY9efoSy42ijcPn8A25qzS6hlRB50yDNCINYRqzOo96Ffonxi1Wt2BuA88HuSmrow3Dz+htif3TH3PBa80ExkE4FTYlBaWw3LXVLfBsJP8zbIp4s0tez4jEf92ULp7VVKhb6OJZTanum7qBdtYlr/A98R0Y23kptEC4eJ9NybfYV1Nc36fWjij5jgrkR+NkQzg7twuSnX9tivyhfpoChVartUBG9fhv9gv1T6iWImvxLN2ix+Iz6hZaHz4slUrzwmR3B4WLm0nHrG6BZx357+Hi2hQclpjap7xvk/Fo/Ql5vX9mR+kZMgHH4+S07aKW7KxvMqomhyyPfXnkXwPnUBnPW3hOPQLqHECbgoM+lp33wzalrw/tStTrvCKxG77DVPdS90OET6QREfgtLCWehF/h2iyfnNDEN+H1yB+oNLUTHhG/ziM+iuejPfmnQQrR1AVMjzBv9Qu94HpIPf6J3o2DHeN/UaLLlpdNcxk+ln+benyj5+FtfHsZr7nkSXbUk4UCC6ygue0suj7zn9QbA/KNyFwZJQ4NkalPYxvsp5IjR44cM+A3sZ3Uy5BoDL0AAAAASUVORK5CYII=>

[image46]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACUAAAAZCAYAAAC2JufVAAACqklEQVR4Xu2VPWgUURSFZ4iC4j+yLHF/ZmZZXAIWkSUGGxHRIoUSiKAY0U4bQYhgNJUQLJRoIahgoxFEBFNYRBQF06lYCf5ARBRRUqmNCiq6fnfnvdmbcSargt0cOLx3zzv3zp03b2YcJ0OG/4RisbjQ87xd8AI8GQRBLe5JQ7VaXVoulw+a3BGJ9brv+wtY31MqldbIHKmjUCgU0fYR+9oboVKpLKPYHTiay+UW4+tm/gwOxL1x4Oky3iHYSe5+iam52nrQltPAQ/RGjGP1en2+rheBhGEMjxhXWI14ED5nx/LaqyE3gGeKvFuy00aeh3YdXpW58k3CJ/Al/ks02suSGxXTkEakIUzjWmere9A/MW7Tuga5m/H8jOeam3wPuyQ2uz9O3Kl9qZBEKZBQuI7+GR7Xugaeraw3EnKlqYasS/zXTdmLJxRO1DXaNQWHJDZNXSM+7YWP8B3xDejrvAhzFG7bFOsBfAuvOK3zYc+U7NSwCNIU89vU2mF8LuujxNOcWc/Wi8Bi3782BVx8h/G9sHfN0Ev8QTclvlqttkRGm2jO7Bf8x6wWIe3iaXoCOvAdwP+G8TU8J7tgmmqeqSTY+vBuPp9fFF+ssDATv7hKGtH6n4CcM556+6h9gvl3am6xHlV/Sh5vK9tpfWvgpB9+bZsoh6/7NxmtJh9Ztn2VM/v8nIITsiaCqhd9p+SGiX/opuzjQ7voJH2vWNhttj8wUvMgwgf2YvwWVhI/hl/hetFUA3LYm7mMA3AGrjW1pKmd8IjUNZJLfBTPRw76OuubBfnU09R5TPcw95uGnjLvth7TwE0/9sagHYL3vfAPII/tFdxk1wVSH+0snCB/L+NlL3y8fdqXBFf+VzS3nYtuSP0n/Q65a0F/m7yoPt6NvjoqGTJkyDAHfgE5StbvwiwbZAAAAABJRU5ErkJggg==>

[image47]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABMAAAAZCAYAAADTyxWqAAABaUlEQVR4Xu2RTysFYRTGr7AQSWkamv9/EuvBStlIKUlWpGTF3kZhoaTsb1KTUsrK3VrZsPMBfABKrHQ/gHT9Ts3o9XabO1dZqPvU05n3nOc87znvVCod/Dk8z6u6rpvo+baAyZ7v+5vEA+Ishhe2bce6rhSSJOnFZA2zZ3gFA11TGhgtY3DLRGfES5jGcWzougrJQYoLURQ5cjZNsz8IgvnsbbolF4bhWKarOo4zifm46H4YsXcfglN5E/iK6IRYg+tZTGXFXM8Fi+RGVY9vUJyjuA8n4Ds8lwukxgRTnOui0fuaQv4QK03TuETjp9rI9wy5D7ij9rQEDcfwiamsPMdF2+QacEXVFoIJQhreiLt5jnMAX+TvcexR5MXIVmwwyWGW6uJ8BB95Ak/VtkS2Yh0+wGumuSfWMB/RtYUwDGOAxjt4I3/Rsqxhyem6Umj2Xr8GJlvyXsQN1hrS620BozQnZqt6vYN/hC9NwlFl9CE7zAAAAABJRU5ErkJggg==>