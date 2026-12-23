# Chạy ứng dụng C++ trên Windows

Chạy từ thư mục gốc trong PowerShell với MinGW-w64 và g++ hỗ trợ C++17. Nếu chỉ cần [đánh giá ba thuật toán](../evaluation/README.md), bạn có thể chạy bằng Python.

## Kiểm tra thuật toán không cần MySQL

```powershell
New-Item -ItemType Directory -Force build | Out-Null
g++ -std=c++17 -O2 evaluation/test_core.cpp models/Item.cpp models/Interaction.cpp core/RatingMatrix.cpp core/SimilarityMatrix.cpp core/Recommender.cpp -o build/test_core.exe
.\build\test_core.exe
```

Bài kiểm tra dùng cùng ví dụ với [kiểm thử Python](../evaluation/test_evaluate.py). Hai người khác cùng tương tác với sản phẩm C. Người đang xét đã xem A và B. Kết quả cần trả về C với điểm khớp phép tính tay. Bài kiểm tra cũng đối chiếu cách xử lý người dùng mới.

## Biên dịch API

1. Chuẩn bị MySQL cục bộ và tạo cơ sở dữ liệu riêng cho dự án. Chương trình có thể tạo bảng, ghi dữ liệu mẫu và cập nhật CSV khi chạy.
2. Nếu chưa có cấu hình, sao chép [db_config.example.h](../data/db_config.example.h) thành `data/db_config.h` rồi điền thông tin kết nối. Git bỏ qua tệp cấu hình cá nhân này.
3. Mở thư mục gốc trong VS Code và nhấn **Ctrl+Shift+B** để chạy [tác vụ build](../.vscode/tasks.json). Hoặc dùng PowerShell như sau.

```powershell
$src = Get-ChildItem models/*.cpp,data/*.cpp,core/*.cpp,services/*.cpp | Select-Object -ExpandProperty FullName
g++ -std=c++17 -O2 -Iinclude -Ithird_party/mysql/include main.cpp $src -Lthird_party/mysql/lib -lmysql -lpthread -lws2_32 -lwsock32 -o recommendation.exe
.\recommendation.exe
```

Khi máy chủ chạy, mở [danh sách sản phẩm](http://localhost:8080/products) hoặc [gợi ý cho U02072](http://localhost:8080/recommend/U02072). Nhấn Ctrl+C để dừng. Dùng môi trường phát triển cục bộ với dữ liệu mẫu.

[Hướng dẫn MySQL Connector/C](../SETUP_MYSQL_CONNECTOR.md) · [Mã API](../main.cpp)
