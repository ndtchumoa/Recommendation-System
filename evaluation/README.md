# Đánh giá danh sách gợi ý

[Quay lại dự án](../README.md) · [Mã thực nghiệm](evaluate.py) · [Số liệu đầy đủ](results.json)

Mỗi phương pháp tạo tối đa 10 gợi ý cho cùng một người. Một gợi ý được tính là trúng nếu sản phẩm đó nằm trong nhóm hàng người này đã mua mà ta giữ riêng để đánh giá.

## Chia dữ liệu

Sau khi [xử lý các dòng lặp](../dataset/README.md), chọn 7.549 người đã mua ít nhất ba sản phẩm khác nhau. Với mỗi người đã mua `n` sản phẩm, lấy ngẫu nhiên `max(1, n // 5)` sản phẩm cho tập validation và cùng số lượng cho tập test. Hai tập không giao nhau. Seed cố định là 42.

Toàn bộ thông tin của cặp được giữ lại, gồm cả lượt xem, giỏ hàng và đánh giá, đều bị loại khỏi tập huấn luyện. Những người mua dưới ba sản phẩm vẫn đóng góp vào tập huấn luyện nhưng không tham gia tính điểm đánh giá.

| Tập | Số cặp | Cách sử dụng |
| --- | ---: | --- |
| Train | 83.621 | Tính điểm phổ biến, độ tương đồng và danh sách gợi ý |
| Validation | 7.614 | Đối chiếu kết quả trước khi đọc tập kiểm tra |
| Test | 7.614 | Báo cáo kết quả cuối cùng |

Dữ liệu không có thời điểm tương tác. Thực nghiệm đo khả năng tìm lại sản phẩm được ẩn ngẫu nhiên. Không có bước dự báo theo thời gian hay tối ưu tham số trên tập test.

## Ba cách xếp hạng

- **Most Popular** xếp theo tổng điểm tương tác của sản phẩm trên tập train. Đây cũng là cách ứng dụng xử lý người dùng mới.
- **User-based CF** chọn tối đa 40 người khác có độ tương đồng cosine dương cao nhất với người đang xét. Điểm của một sản phẩm là trung bình có trọng số của những người trong nhóm đã tương tác với sản phẩm đó.
- **Item-based CF** tính cosine giữa các cột sản phẩm. Với mỗi ứng viên, lấy trung bình điểm của các sản phẩm người dùng đã xem, dùng cosine làm trọng số. Thực nghiệm dùng toàn bộ sản phẩm có trọng số dương như [mã C++](../core/Recommender.cpp).

Cả ba cách đều loại sản phẩm đã có trong lịch sử train. Nếu bằng điểm, bản Python ưu tiên mã nhỏ hơn theo thứ tự từ điển. Ứng dụng C++ giữ thứ tự duyệt khi bằng điểm và API trả tối đa 20 sản phẩm. Các số liệu ở đây đo bản Python tại K = 10 trên dữ liệu đã làm sạch.

## Đọc kết quả

**Precision@10** là số sản phẩm trúng chia cho 10. **Recall@10** là số sản phẩm trúng chia cho số sản phẩm giữ lại của người đó. **NDCG@10** ưu tiên kết quả đúng ở đầu danh sách. Một sản phẩm đúng tại vị trí `j` đóng góp `1/log2(j+1)`, sau đó tổng điểm được chia cho điểm của danh sách lý tưởng. Các chỉ số được tính cho từng người rồi lấy trung bình.

| Validation | Precision@10 | Recall@10 | NDCG@10 |
| --- | ---: | ---: | ---: |
| Most Popular | 0,2212% | 2,1990% | 0,010032 |
| User-based CF | 0,1841% | 1,8347% | 0,007751 |
| Item-based CF | 0,2080% | 2,0731% | 0,009513 |

[Xem bảng test](../README.md#kết-quả-trên-tập-kiểm-tra) · [Chạy lại thực nghiệm](../README.md#chạy-lại-thực-nghiệm)

Kết quả chỉ phản ánh một lần chia dữ liệu. Chênh lệch nhỏ giữa hai cách xếp hạng chưa đủ để kết luận phương pháp nào tốt hơn trên người dùng thực.
