# Dữ liệu mô phỏng

Ba tệp CSV được dùng để chạy [thực nghiệm gợi ý](../evaluation/README.md). Các số liệu dưới đây ứng với bản CSV đi kèm dự án.

| Tệp | Nội dung |
| --- | --- |
| `users.csv` | 9.992 mã người dùng khác nhau |
| `items.csv` | 500 mã sản phẩm |
| `interactions.csv` | 100.014 dòng gồm mã người dùng, mã sản phẩm, lượt xem, thêm vào giỏ, mua và đánh giá |

Phần đánh giá chỉ dùng mã từ hai danh mục và các trường tương tác. 163 dòng tham chiếu đến mã ngoài danh mục được bỏ qua. Với các cặp trùng, bản ghi cuối cùng trong tệp thay thế bản ghi trước theo cách [RatingMatrix](../core/RatingMatrix.cpp) lưu điểm. Có 1.002 dòng bị thay thế. Thứ tự dòng trong tệp không cho biết thứ tự giao dịch.

Sau xử lý còn 98.849 cặp có điểm dương của 9.987 người. Độ thưa được tính trên toàn bộ danh mục theo công thức `1 - 98.849 / (9.992 × 500)`.

## Tạo dữ liệu khác

[DataCreator.py](../data/DataCreator.py) dùng pandas và Faker để sinh dữ liệu ngẫu nhiên. Chạy chương trình sẽ ghi đè cả ba tệp CSV. Nếu muốn đối chiếu với kết quả đã công bố, hãy dùng các tệp hiện có. Các tệp SQL là dữ liệu mẫu riêng cho MySQL và không tham gia thực nghiệm.
