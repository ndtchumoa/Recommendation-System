# Recommendation System

**Xây dựng hệ thống gợi ý sản phẩm bằng phương pháp lọc cộng tác (Item-based Collaborative Filtering)**

[Kết quả thực nghiệm](evaluation/README.md) · [Cách chạy ứng dụng](services/README.md) · [Dữ liệu](dataset/README.md) · [Báo cáo đồ án](report/main.pdf)

Khi một người đã xem hoặc mua vài sản phẩm, liệu lịch sử đó có giúp gợi ý chính xác hơn việc xếp sản phẩm theo độ phổ biến trên toàn hệ thống?

Trên dữ liệu mô phỏng của dự án, hai cách cho kết quả gần nhau. Với 10 gợi ý cho mỗi người, Item-based CF tìm lại được **2,28%** số sản phẩm đã mua trong tập kiểm tra, tính trung bình trên **7.549 người dùng**. Cách xếp theo tổng điểm tương tác đạt **2,27%** và có điểm NDCG cao hơn.

![So sánh NDCG của ba phương pháp trên tập kiểm tra](evaluation/ranking.svg)

## Cách tạo danh sách gợi ý

Chương trình C++ đọc lịch sử tương tác và tính điểm cho từng cặp người dùng – sản phẩm. Một lượt xem được 1 điểm, thêm vào giỏ được 2 điểm, mua hàng được 5 điểm. Mỗi sao đánh giá cộng thêm 3 điểm.

Ví dụ, một người xem sản phẩm hai lần, thêm vào giỏ một lần, mua một lần và đánh giá 4 sao. Tổng điểm là **2 + 2 + 5 + 12 = 21**.

Mỗi sản phẩm được biểu diễn bằng một vectơ điểm của những người đã tương tác với nó. Hệ thống dùng độ tương đồng cosine để tìm những sản phẩm có nhóm người dùng giống nhau. Với từng sản phẩm chưa xem, hệ thống lấy trung bình điểm lịch sử của người dùng, đặt trọng số cao hơn cho những sản phẩm tương tự. Người chưa có lịch sử nhận danh sách xếp theo tổng điểm tương tác.

## Kết quả trên tập kiểm tra

| Phương pháp | Precision@10 | Recall@10 | NDCG@10 |
| --- | ---: | ---: | ---: |
| Most Popular | **0,2305%** | 2,2718% | **0,010944** |
| User-based CF | 0,1974% | 1,9539% | 0,008840 |
| Item-based CF | 0,2292% | **2,2784%** | 0,010191 |

Từ 100.014 dòng tương tác, sau khi đối chiếu mã và xử lý các cặp lặp lại, còn 98.849 cặp người dùng – sản phẩm. Khoảng 98,02% số ô trong ma trận không có tương tác.

[Chương trình sinh dữ liệu](data/DataCreator.py) chọn người dùng và sản phẩm ngẫu nhiên, độc lập với nhau. Vì vậy, lịch sử mua hàng ít phản ánh sở thích riêng. Kết quả trên chưa cho thấy lợi thế rõ ràng của việc cá nhân hóa. Cần kiểm tra thêm trên lịch sử mua hàng thực có thời gian giao dịch trước khi kết luận về khả năng dự đoán lần mua tiếp theo.

## Chạy lại thực nghiệm

Từ thư mục gốc, chạy các lệnh sau với Python 3.10 trở lên. Các lệnh chỉ dùng thư viện chuẩn và dữ liệu CSV có sẵn.

```bash
python evaluation/evaluate.py
python evaluation/chart.py
python -B evaluation/test_evaluate.py
```

Lệnh đầu ghi kết quả vào [results.json](evaluation/results.json). Lệnh thứ hai vẽ lại biểu đồ ở trên. Lệnh cuối kiểm tra cách chia dữ liệu, tính điểm và xếp hạng.

## Mã nguồn

| Thư mục | Nội dung |
| --- | --- |
| [models](models/) | Người dùng, sản phẩm và công thức tính điểm tương tác |
| [data](data/) | Đọc CSV, kết nối MySQL, cấu trúc dữ liệu và mã sinh dữ liệu mẫu |
| [dataset](dataset/README.md) | Các tệp CSV và SQL mẫu |
| [core](core/) | Ma trận điểm, độ tương đồng và thuật toán gợi ý |
| [services](services/README.md) | Nghiệp vụ người dùng, sản phẩm và tương tác |
| [evaluation](evaluation/README.md) | Thực nghiệm độc lập bằng Python và kiểm thử thuật toán C++ |
| [report](report/) | Báo cáo PDF và mã nguồn LaTeX |

Ứng dụng dùng C++17, Crow và MySQL. [Hướng dẫn biên dịch trên Windows](services/README.md) có cả cách kiểm tra thuật toán C++ riêng mà không cần khởi động máy chủ.
